import os
import sys
import json
import time
import asyncio
from pathlib import Path
sys.path.append("../")
from hirag import HiRAG, QueryParam
import os
import logging
import numpy as np
import tiktoken
import yaml
from openai import AsyncOpenAI, OpenAI
from dataclasses import dataclass
from hirag.base import BaseKVStorage
from hirag._utils import compute_args_hash
from pageindex import get_page_tokens, page_index_main, txt_to_tree
from pageindex.utils import ConfigLoader

logging.basicConfig(level=logging.WARNING)
logging.getLogger("HiRAG").setLevel(logging.INFO)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET = "science"
EDUSCOPEQA_DATASETS = {"history", "literature", "science"}


def is_eduscopeqa_dataset(dataset_name: str) -> bool:
    return dataset_name in EDUSCOPEQA_DATASETS


def get_dataset_root(dataset_name: str) -> Path:
    if is_eduscopeqa_dataset(dataset_name):
        return PROJECT_ROOT / "eval" / "datasets" / "EduScopeQA" / dataset_name
    return PROJECT_ROOT / "eval" / "datasets" / dataset_name


DATASET_ROOT = get_dataset_root(DATASET)
SOURCE_INPUT_DIR = DATASET_ROOT / "input"
TREE_STRUCTURE_DIR = DATASET_ROOT / "tree_structures"
file_path = None if is_eduscopeqa_dataset(DATASET) else str(DATASET_ROOT / f"{DATASET}_unique_contexts.json")
WORKING_DIR = str(DATASET_ROOT / "work_dir_deepseekV2.5_hi")

with open(PROJECT_ROOT / 'config.yaml', 'r', encoding='utf-8') as file:
    config = yaml.safe_load(file)

# Extract configurations
MODEL = config['deepseek']['model']
DEEPSEEK_API_KEY = config['deepseek']['api_key']
DEEPSEEK_URL = config['deepseek']['base_url']

GLM_MODEL = config['glm']['model']
GLM_API_KEY = config['glm']['api_key']
GLM_URL = config['glm']['base_url']

OPENAI_MODEL = config['openai']['model']
OPENAI_API_KEY = config['openai']['api_key']
OPENAI_URL = config['openai']['base_url']

TOTAL_TOKEN_COST = 0
TOTAL_API_CALL_COST = 0

tokenizer = tiktoken.get_encoding("cl100k_base")

@dataclass
class EmbeddingFunc:
    embedding_dim: int
    max_token_size: int
    func: callable

    async def __call__(self, *args, **kwargs) -> np.ndarray:
        return await self.func(*args, **kwargs)

def wrap_embedding_func_with_attrs(**kwargs):
    """Wrap a function with attributes"""

    def final_decro(func) -> EmbeddingFunc:
        new_func = EmbeddingFunc(**kwargs, func=func)
        return new_func

    return final_decro


def build_pageindex_pdf_opt():
    return ConfigLoader().load(
        {
            "model": MODEL,
            "llm_max_concurrency": 8,
            "toc_check_page_num": 20,
            "toc_page_range": None,
            "max_page_num_each_node": 10,
            "max_token_num_each_node": 20000,
            "if_add_node_id": "yes",
            "if_add_node_summary": "yes",
            "if_add_doc_description": "yes",
            "if_add_node_text": "yes",
            "if_add_page_labels": "no",
            "output_dir": str(DATASET_ROOT / "trees"),
        }
    )


def save_tree_structure(tree_structure, output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(tree_structure, f, ensure_ascii=False, indent=2)


def read_pdf_text(pdf_path: Path) -> str:
    page_list = get_page_tokens(str(pdf_path))
    return "\n".join(page_text or "" for page_text, _ in page_list)


async def build_tree_and_collect_documents() -> list[str]:
    if not is_eduscopeqa_dataset(DATASET):
        if file_path is None:
            raise ValueError("file_path is not configured for the selected dataset")
        with open(file_path, mode="r", encoding="utf-8") as f:
            return json.load(f)[:100]

    if not SOURCE_INPUT_DIR.exists():
        raise FileNotFoundError(f"Input directory not found: {SOURCE_INPUT_DIR}")

    documents = []
    supported_suffixes = {".txt", ".pdf"}
    source_files = [p for p in sorted(SOURCE_INPUT_DIR.iterdir()) if p.is_file() and p.suffix.lower() in supported_suffixes]

    if not source_files:
        raise FileNotFoundError(f"No supported documents found in: {SOURCE_INPUT_DIR}")

    for source_file in source_files:
        print(f"Preprocessing source file with pageindex: {source_file.name}")
        suffix = source_file.suffix.lower()
        if suffix == ".txt":
            tree_structure = await txt_to_tree(
                txt_path=str(source_file),
                chunk_chars=12000,
                llm_max_concurrency=8,
                if_add_node_summary="yes",
                summary_token_threshold=200,
                model=MODEL,
                if_add_doc_description="yes",
                if_add_node_text="yes",
                if_add_node_id="yes",
            )
            document_text = source_file.read_text(encoding="utf-8")
        elif suffix == ".pdf":
            tree_structure = await page_index_main(str(source_file), build_pageindex_pdf_opt())
            document_text = read_pdf_text(source_file)
        else:
            continue

        save_tree_structure(tree_structure, TREE_STRUCTURE_DIR / f"{source_file.stem}_structure.json")
        documents.append(document_text)

    print(f"Generated tree structures for {len(documents)} source documents in {TREE_STRUCTURE_DIR}")
    return documents

@wrap_embedding_func_with_attrs(embedding_dim=2048, max_token_size=8192)
async def GLM_embedding(texts: list[str]) -> np.ndarray:
    model_name = "embedding-3"
    client = OpenAI(
        api_key=GLM_API_KEY,
        base_url="https://open.bigmodel.cn/api/paas/v4/"
    ) 
    embedding = client.embeddings.create(
        input=texts,
        model=model_name,
    )
    final_embedding = [d.embedding for d in embedding.data]
    return np.array(final_embedding)


async def deepseepk_model_if_cache(
    prompt, system_prompt=None, history_messages=[], **kwargs
) -> str:
    global TOTAL_TOKEN_COST
    global TOTAL_API_CALL_COST

    openai_async_client = AsyncOpenAI(
        api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_URL
    )
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})

    # Get the cached response if having-------------------
    hashing_kv: BaseKVStorage = kwargs.pop("hashing_kv", None)
    messages.extend(history_messages)
    messages.append({"role": "user", "content": prompt})
    if hashing_kv is not None:
        args_hash = compute_args_hash(MODEL, messages)
        if_cache_return = await hashing_kv.get_by_id(args_hash)
        if if_cache_return is not None:
            return if_cache_return["return"]
    # -----------------------------------------------------
    retry_time = 3
    try:
        # logging token cost
        cur_token_cost = len(tokenizer.encode(messages[0]['content']))
        TOTAL_TOKEN_COST += cur_token_cost
        # logging api call cost
        TOTAL_API_CALL_COST += 1
        # request
        response = await openai_async_client.chat.completions.create(
            model=MODEL, messages=messages, **kwargs
        )
    except Exception as e:
        print(f"Retry for Error: {e}")
        retry_time -= 1
        response = ""
    
    if response == "":
        return response

    # Cache the response if having-------------------
    if hashing_kv is not None:
        await hashing_kv.upsert(
            {args_hash: {"return": response.choices[0].message.content, "model": MODEL}}
        )
    # -----------------------------------------------------
    return response.choices[0].message.content


if __name__ == "__main__":
    if is_eduscopeqa_dataset(DATASET):
        unique_contexts = asyncio.run(build_tree_and_collect_documents())
    else:
        with open(file_path, mode="r", encoding="utf-8") as f:
            unique_contexts = json.load(f)[:100]

    # graph_func = HiRAG(
    #     working_dir=WORKING_DIR, 
    #     enable_llm_cache=True,
    #     embedding_func=GLM_embedding,
    #     best_model_func=deepseepk_model_if_cache,
    #     cheap_model_func=deepseepk_model_if_cache,
    #     enable_hierachical_mode=True, 
    #     embedding_func_max_async=8,
    #     enable_naive_rag=True)

    # graph_func.insert(unique_contexts)
    # logging.info(f"[Total token cost: {TOTAL_TOKEN_COST}]")
    # logging.info(f"[Total api call cost: {TOTAL_API_CALL_COST}]")