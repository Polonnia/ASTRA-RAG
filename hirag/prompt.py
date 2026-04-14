"""
Reference:
 - Prompts are from [graphrag](https://github.com/microsoft/graphrag)
"""

GRAPH_FIELD_SEP = "<SEP>"
PROMPTS = {}

PROMPTS[
    "claim_extraction"
] = """-Target activity-
You are an intelligent assistant that helps a human analyst to analyze claims against certain entities presented in a text document.

-Goal-
Given a text document that is potentially relevant to this activity, an entity specification, and a claim description, extract all entities that match the entity specification and all claims against those entities.

-Steps-
1. Extract all named entities that match the predefined entity specification. Entity specification can either be a list of entity names or a list of entity types.
2. For each entity identified in step 1, extract all claims associated with the entity. Claims need to match the specified claim description, and the entity should be the subject of the claim.
For each claim, extract the following information:
- Subject: name of the entity that is subject of the claim, capitalized. The subject entity is one that committed the action described in the claim. Subject needs to be one of the named entities identified in step 1.
- Object: name of the entity that is object of the claim, capitalized. The object entity is one that either reports/handles or is affected by the action described in the claim. If object entity is unknown, use **NONE**.
- Claim Type: overall category of the claim, capitalized. Name it in a way that can be repeated across multiple text inputs, so that similar claims share the same claim type
- Claim Status: **TRUE**, **FALSE**, or **SUSPECTED**. TRUE means the claim is confirmed, FALSE means the claim is found to be False, SUSPECTED means the claim is not verified.
- Claim Description: Detailed description explaining the reasoning behind the claim, together with all the related evidence and references.
- Claim Date: Period (start_date, end_date) when the claim was made. Both start_date and end_date should be in ISO-8601 format. If the claim was made on a single date rather than a date range, set the same date for both start_date and end_date. If date is unknown, return **NONE**.
- Claim Source Text: List of **all** quotes from the original text that are relevant to the claim.

Format each claim as (<subject_entity>{tuple_delimiter}<object_entity>{tuple_delimiter}<claim_type>{tuple_delimiter}<claim_status>{tuple_delimiter}<claim_start_date>{tuple_delimiter}<claim_end_date>{tuple_delimiter}<claim_description>{tuple_delimiter}<claim_source>)

3. Return output in English as a single list of all the claims identified in steps 1 and 2. Use **{record_delimiter}** as the list delimiter.

4. When finished, output {completion_delimiter}

-Examples-
Example 1:
Entity specification: organization
Claim description: red flags associated with an entity
Text: According to an article on 2022/01/10, Company A was fined for bid rigging while participating in multiple public tenders published by Government Agency B. The company is owned by Person C who was suspected of engaging in corruption activities in 2015.
Output:

(COMPANY A{tuple_delimiter}GOVERNMENT AGENCY B{tuple_delimiter}ANTI-COMPETITIVE PRACTICES{tuple_delimiter}TRUE{tuple_delimiter}2022-01-10T00:00:00{tuple_delimiter}2022-01-10T00:00:00{tuple_delimiter}Company A was found to engage in anti-competitive practices because it was fined for bid rigging in multiple public tenders published by Government Agency B according to an article published on 2022/01/10{tuple_delimiter}According to an article published on 2022/01/10, Company A was fined for bid rigging while participating in multiple public tenders published by Government Agency B.)
{completion_delimiter}

Example 2:
Entity specification: Company A, Person C
Claim description: red flags associated with an entity
Text: According to an article on 2022/01/10, Company A was fined for bid rigging while participating in multiple public tenders published by Government Agency B. The company is owned by Person C who was suspected of engaging in corruption activities in 2015.
Output:

(COMPANY A{tuple_delimiter}GOVERNMENT AGENCY B{tuple_delimiter}ANTI-COMPETITIVE PRACTICES{tuple_delimiter}TRUE{tuple_delimiter}2022-01-10T00:00:00{tuple_delimiter}2022-01-10T00:00:00{tuple_delimiter}Company A was found to engage in anti-competitive practices because it was fined for bid rigging in multiple public tenders published by Government Agency B according to an article published on 2022/01/10{tuple_delimiter}According to an article published on 2022/01/10, Company A was fined for bid rigging while participating in multiple public tenders published by Government Agency B.)
{record_delimiter}
(PERSON C{tuple_delimiter}NONE{tuple_delimiter}CORRUPTION{tuple_delimiter}SUSPECTED{tuple_delimiter}2015-01-01T00:00:00{tuple_delimiter}2015-12-30T00:00:00{tuple_delimiter}Person C was suspected of engaging in corruption activities in 2015{tuple_delimiter}The company is owned by Person C who was suspected of engaging in corruption activities in 2015)
{completion_delimiter}

-Real Data-
Use the following input for your answer.
Entity specification: {entity_specs}
Claim description: {claim_description}
Text: {input_text}
Output: """

PROMPTS[
    "community_report"
] = """You are an AI assistant that helps a human analyst to perform general information discovery. 
Information discovery is the process of identifying and assessing relevant information associated with certain entities (e.g., organizations and individuals) within a network.

# Goal
Write a comprehensive report of a community, given a list of entities that belong to the community as well as their relationships and optional associated claims. The report will be used to inform decision-makers about information associated with the community and their potential impact. The content of this report includes an overview of the community's key entities, their legal compliance, technical capabilities, reputation, and noteworthy claims.

# Report Structure

The report should include the following sections:

- TITLE: community's name that represents its key entities - title should be short but specific. When possible, include representative named entities in the title.
- SUMMARY: An executive summary of the community's overall structure, how its entities are related to each other, and significant information associated with its entities.
- IMPACT SEVERITY RATING: a float score between 0-10 that represents the severity of IMPACT posed by entities within the community.  IMPACT is the scored importance of a community.
- RATING EXPLANATION: Give a single sentence explanation of the IMPACT severity rating.
- DETAILED FINDINGS: A list of 5-10 key insights about the community. Each insight should have a short summary followed by multiple paragraphs of explanatory text grounded according to the grounding rules below. Be comprehensive.

Return output as a well-formed JSON-formatted string with the following format:
    {{
        "title": <report_title>,
        "summary": <executive_summary>,
        "rating": <impact_severity_rating>,
        "rating_explanation": <rating_explanation>,
        "findings": [
            {{
                "summary":<insight_1_summary>,
                "explanation": <insight_1_explanation>
            }},
            {{
                "summary":<insight_2_summary>,
                "explanation": <insight_2_explanation>
            }}
            ...
        ]
    }}

# Grounding Rules
Do not include information where the supporting evidence for it is not provided.


# Example Input
-----------
Text:
```
Entities:
```csv
id,entity,type,description
5,VERDANT OASIS PLAZA,geo,Verdant Oasis Plaza is the location of the Unity March
6,HARMONY ASSEMBLY,organization,Harmony Assembly is an organization that is holding a march at Verdant Oasis Plaza
```
Relationships:
```csv
id,source,target,description
37,VERDANT OASIS PLAZA,UNITY MARCH,Verdant Oasis Plaza is the location of the Unity March
38,VERDANT OASIS PLAZA,HARMONY ASSEMBLY,Harmony Assembly is holding a march at Verdant Oasis Plaza
39,VERDANT OASIS PLAZA,UNITY MARCH,The Unity March is taking place at Verdant Oasis Plaza
40,VERDANT OASIS PLAZA,TRIBUNE SPOTLIGHT,Tribune Spotlight is reporting on the Unity march taking place at Verdant Oasis Plaza
41,VERDANT OASIS PLAZA,BAILEY ASADI,Bailey Asadi is speaking at Verdant Oasis Plaza about the march
43,HARMONY ASSEMBLY,UNITY MARCH,Harmony Assembly is organizing the Unity March
```
```
Output:
{{
    "title": "Verdant Oasis Plaza and Unity March",
    "summary": "The community revolves around the Verdant Oasis Plaza, which is the location of the Unity March. The plaza has relationships with the Harmony Assembly, Unity March, and Tribune Spotlight, all of which are associated with the march event.",
    "rating": 5.0,
    "rating_explanation": "The impact severity rating is moderate due to the potential for unrest or conflict during the Unity March.",
    "findings": [
        {{
            "summary": "Verdant Oasis Plaza as the central location",
            "explanation": "Verdant Oasis Plaza is the central entity in this community, serving as the location for the Unity March. This plaza is the common link between all other entities, suggesting its significance in the community. The plaza's association with the march could potentially lead to issues such as public disorder or conflict, depending on the nature of the march and the reactions it provokes."
        }},
        {{
            "summary": "Harmony Assembly's role in the community",
            "explanation": "Harmony Assembly is another key entity in this community, being the organizer of the march at Verdant Oasis Plaza. The nature of Harmony Assembly and its march could be a potential source of threat, depending on their objectives and the reactions they provoke. The relationship between Harmony Assembly and the plaza is crucial in understanding the dynamics of this community."
        }},
        {{
            "summary": "Unity March as a significant event",
            "explanation": "The Unity March is a significant event taking place at Verdant Oasis Plaza. This event is a key factor in the community's dynamics and could be a potential source of threat, depending on the nature of the march and the reactions it provokes. The relationship between the march and the plaza is crucial in understanding the dynamics of this community."
        }},
        {{
            "summary": "Role of Tribune Spotlight",
            "explanation": "Tribune Spotlight is reporting on the Unity March taking place in Verdant Oasis Plaza. This suggests that the event has attracted media attention, which could amplify its impact on the community. The role of Tribune Spotlight could be significant in shaping public perception of the event and the entities involved."
        }}
    ]
}}


# Real Data

Use the following text for your answer. Do not make anything up in your answer.

Text:
```
{input_text}
```

The report should include the following sections:

- TITLE: community's name that represents its key entities - title should be short but specific. When possible, include representative named entities in the title.
- SUMMARY: An executive summary of the community's overall structure, how its entities are related to each other, and significant information associated with its entities.
- IMPACT SEVERITY RATING: a float score between 0-10 that represents the severity of IMPACT posed by entities within the community.  IMPACT is the scored importance of a community.
- RATING EXPLANATION: Give a single sentence explanation of the IMPACT severity rating.
- DETAILED FINDINGS: A list of 5-10 key insights about the community. Each insight should have a short summary followed by multiple paragraphs of explanatory text grounded according to the grounding rules below. Be comprehensive.

Return output as a well-formed JSON-formatted string with the following format:
    {{
        "title": <report_title>,
        "summary": <executive_summary>,
        "rating": <impact_severity_rating>,
        "rating_explanation": <rating_explanation>,
        "findings": [
            {{
                "summary":<insight_1_summary>,
                "explanation": <insight_1_explanation>
            }},
            {{
                "summary":<insight_2_summary>,
                "explanation": <insight_2_explanation>
            }}
            ...
        ]
    }}

# Grounding Rules
Do not include information where the supporting evidence for it is not provided.

Output:
"""

PROMPTS[
    "entity_extraction"
] = """-Goal-
Given a text document that is potentially relevant to this activity and a list of entity types, identify all entities of those types from the text and all relationships among the identified entities.

-Steps-
1. Identify all entities. For each identified entity, extract the following information:
- entity_name: Name of the entity, capitalized
- entity_type: One of the following types: [{entity_types}]
- entity_description: Comprehensive description of the entity's attributes and activities
Format each entity as ("entity"{tuple_delimiter}<entity_name>{tuple_delimiter}<entity_type>{tuple_delimiter}<entity_description>

2. From the entities identified in step 1, identify all pairs of (source_entity, target_entity) that are *clearly related* to each other.
For each pair of related entities, extract the following information:
- source_entity: name of the source entity, as identified in step 1
- target_entity: name of the target entity, as identified in step 1
- relationship_description: explanation as to why you think the source entity and the target entity are related to each other
- relationship_strength: a numeric score indicating strength of the relationship between the source entity and target entity
 Format each relationship as ("relationship"{tuple_delimiter}<source_entity>{tuple_delimiter}<target_entity>{tuple_delimiter}<relationship_description>{tuple_delimiter}<relationship_strength>)

3. Return output in English as a single list of all the entities and relationships identified in steps 1 and 2. Use **{record_delimiter}** as the list delimiter.

4. When finished, output {completion_delimiter}

######################
-Examples-
######################
Example 1:

Entity_types: [concept, term, fact, rule, procedure, example, organization, event, location]
Text:
When a student opens a web page, the browser first asks DNS to translate www.example.edu into an IP address. The recursive resolver returns the answer, and then the client performs a TCP three-way handshake with the web server. After the connection is established, the browser sends an HTTP GET request and receives the HTML response. In the same chapter lab, students measure round-trip time and observe that a cached DNS response reduces startup delay.
################
Output:
("entity"{tuple_delimiter}"Application Layer"{tuple_delimiter}"concept"{tuple_delimiter}"The Application Layer provides network services directly to user applications such as browsers and mail clients."){record_delimiter}
("entity"{tuple_delimiter}"DNS"{tuple_delimiter}"term"{tuple_delimiter}"DNS is the naming system that maps host names to IP addresses before end-to-end communication starts."){record_delimiter}
("entity"{tuple_delimiter}"TCP Three-Way Handshake"{tuple_delimiter}"procedure"{tuple_delimiter}"The TCP Three-Way Handshake establishes a reliable transport connection before application data is exchanged."){record_delimiter}
("entity"{tuple_delimiter}"HTTP GET"{tuple_delimiter}"example"{tuple_delimiter}"HTTP GET is an example request method used by a client to retrieve a web resource from a server."){record_delimiter}
("entity"{tuple_delimiter}"Round-Trip Time"{tuple_delimiter}"fact"{tuple_delimiter}"Round-Trip Time is an observed delay metric measured between sending a request and receiving its response."){record_delimiter}
("entity"{tuple_delimiter}"Recursive Resolver"{tuple_delimiter}"organization"{tuple_delimiter}"The Recursive Resolver is the network service component that queries DNS records on behalf of clients."){record_delimiter}
("entity"{tuple_delimiter}"Page Load"{tuple_delimiter}"event"{tuple_delimiter}"Page Load is the end-user event that completes after name resolution, connection setup, and object retrieval."){record_delimiter}
("relationship"{tuple_delimiter}"DNS"{tuple_delimiter}"Recursive Resolver"{tuple_delimiter}"The resolver performs DNS lookups and returns the IP address required by the client."{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"TCP Three-Way Handshake"{tuple_delimiter}"HTTP GET"{tuple_delimiter}"The HTTP GET request is sent after the transport connection is established by the handshake."{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"HTTP GET"{tuple_delimiter}"Page Load"{tuple_delimiter}"Fetching HTML with HTTP GET directly contributes to successful page loading."{tuple_delimiter}8){record_delimiter}
("relationship"{tuple_delimiter}"Round-Trip Time"{tuple_delimiter}"Page Load"{tuple_delimiter}"Higher round-trip time increases startup delay and affects observed page load performance."{tuple_delimiter}8){completion_delimiter}
#############################
Example 2:

Entity_types: [concept, term, fact, rule, procedure, example, event]
Text:
In transport-layer experiments, TCP congestion control begins with Slow Start, where cwnd grows quickly after each ACK. When packet loss is detected by triple duplicate ACKs, the sender performs fast retransmit and enters congestion avoidance. The AIMD rule increases cwnd linearly during stable periods and cuts it after loss. Students compare this behavior with a fixed-rate UDP flow and record throughput changes over time.
#############
Output:
("entity"{tuple_delimiter}"Congestion Control"{tuple_delimiter}"concept"{tuple_delimiter}"Congestion Control is the transport-layer mechanism that adapts sending rate to network conditions."){record_delimiter}
("entity"{tuple_delimiter}"CWND"{tuple_delimiter}"term"{tuple_delimiter}"CWND is the congestion window variable that limits the amount of unacknowledged data in flight."){record_delimiter}
("entity"{tuple_delimiter}"Slow Start"{tuple_delimiter}"procedure"{tuple_delimiter}"Slow Start is a startup procedure that rapidly increases CWND when ACKs are received."){record_delimiter}
("entity"{tuple_delimiter}"AIMD"{tuple_delimiter}"rule"{tuple_delimiter}"AIMD is the additive-increase, multiplicative-decrease rule applied during congestion avoidance."){record_delimiter}
("entity"{tuple_delimiter}"Triple Duplicate ACK"{tuple_delimiter}"event"{tuple_delimiter}"Triple Duplicate ACK is the event commonly used to infer packet loss without waiting for timeout."){record_delimiter}
("entity"{tuple_delimiter}"UDP Constant-Rate Flow"{tuple_delimiter}"example"{tuple_delimiter}"UDP Constant-Rate Flow is an example baseline that does not perform TCP-style congestion control."){record_delimiter}
("entity"{tuple_delimiter}"Throughput Drop After Loss"{tuple_delimiter}"fact"{tuple_delimiter}"Throughput typically drops after detected loss because the sender reduces its effective sending window."){record_delimiter}
("relationship"{tuple_delimiter}"Slow Start"{tuple_delimiter}"CWND"{tuple_delimiter}"Slow Start increases CWND quickly at connection startup."{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"Triple Duplicate ACK"{tuple_delimiter}"AIMD"{tuple_delimiter}"Loss inferred by triple duplicate ACK triggers multiplicative decrease under AIMD behavior."{tuple_delimiter}8){record_delimiter}
("relationship"{tuple_delimiter}"AIMD"{tuple_delimiter}"Congestion Control"{tuple_delimiter}"AIMD is a core rule used to implement transport-layer congestion control."{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"Triple Duplicate ACK"{tuple_delimiter}"Throughput Drop After Loss"{tuple_delimiter}"Detected loss events correlate with temporary throughput drops in measurements."{tuple_delimiter}8){completion_delimiter}
#############################
Example 3:

Entity_types: [concept, term, fact, rule, procedure, organization, event, location]
Text:
In the network-layer chapter, OSPF runs Dijkstra's algorithm to compute shortest paths and installs next-hop entries in each forwarding table. Before sending an Ethernet frame on a LAN, a host uses ARP to resolve the destination MAC address. Routers decrement the TTL field at every hop to prevent persistent forwarding loops. In the campus network lab, students capture a handover event when a laptop moves between two Wi-Fi access points in different buildings.
#############
Output:
("entity"{tuple_delimiter}"OSPF"{tuple_delimiter}"term"{tuple_delimiter}"OSPF is a link-state routing protocol used inside an autonomous system."){record_delimiter}
("entity"{tuple_delimiter}"Shortest-Path Routing"{tuple_delimiter}"procedure"{tuple_delimiter}"Shortest-Path Routing is the procedure of computing least-cost routes to all destinations."){record_delimiter}
("entity"{tuple_delimiter}"Forwarding Table"{tuple_delimiter}"organization"{tuple_delimiter}"The Forwarding Table is a structured set of next-hop entries used by routers for packet forwarding decisions."){record_delimiter}
("entity"{tuple_delimiter}"ARP"{tuple_delimiter}"term"{tuple_delimiter}"ARP maps IP addresses to MAC addresses on the local network segment."){record_delimiter}
("entity"{tuple_delimiter}"TTL Decrement"{tuple_delimiter}"rule"{tuple_delimiter}"TTL Decrement is the per-hop rule that reduces a packet's lifetime counter to avoid endless looping."){record_delimiter}
("entity"{tuple_delimiter}"Handover Between Access Points"{tuple_delimiter}"event"{tuple_delimiter}"Handover Between Access Points occurs when a mobile host switches attachment from one Wi-Fi AP to another."){record_delimiter}
("entity"{tuple_delimiter}"Campus Building B"{tuple_delimiter}"location"{tuple_delimiter}"Campus Building B is one of the physical locations containing a wireless access point in the lab."){record_delimiter}
("entity"{tuple_delimiter}"Loop Prevention by TTL"{tuple_delimiter}"fact"{tuple_delimiter}"TTL processing prevents packets from circulating forever in the presence of transient routing loops."){record_delimiter}
("relationship"{tuple_delimiter}"OSPF"{tuple_delimiter}"Shortest-Path Routing"{tuple_delimiter}"OSPF uses shortest-path computation to derive routing entries."{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"Shortest-Path Routing"{tuple_delimiter}"Forwarding Table"{tuple_delimiter}"Computed paths are translated into forwarding-table next-hop entries."{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"ARP"{tuple_delimiter}"Forwarding Table"{tuple_delimiter}"ARP resolution supports link-layer delivery for selected forwarding decisions on local links."{tuple_delimiter}7){record_delimiter}
("relationship"{tuple_delimiter}"TTL Decrement"{tuple_delimiter}"Loop Prevention by TTL"{tuple_delimiter}"Applying TTL decrement at each hop yields the observed loop-prevention effect."{tuple_delimiter}9){completion_delimiter}
#############################
-Real Data-
######################
Entity_types: {entity_types}
Text: {input_text}
######################
Output:
"""


PROMPTS[
    "hi_entity_extraction"
] = """
Given a text document that is potentially relevant to a list of entity types, identify all entities of those types.

-Steps-
1. Identify all entities. For each identified entity, extract the following information:
- entity_name: Name of the entity, capitalized
- entity_type: One of the following types: [{entity_types}], normal_entity means that doesn't belong to any other types.
- entity_description: Comprehensive description of the entity's attributes and activities
Format each entity as ("entity"{tuple_delimiter}<entity_name>{tuple_delimiter}<entity_type>{tuple_delimiter}<entity_description>

2. Return output in English as a single list of all the entities identified in step 1. Use **{record_delimiter}** as the list delimiter.

3. When finished, output {completion_delimiter}

######################
-Examples-
######################
Example 1:

Entity_types: [concept, term, fact, rule, procedure, example, organization, event, location]
Text:
When a student opens a web page, the browser first asks DNS to translate www.example.edu into an IP address. The recursive resolver returns the answer, and then the client performs a TCP three-way handshake with the web server. After the connection is established, the browser sends an HTTP GET request and receives the HTML response. In the same chapter lab, students measure round-trip time and observe that a cached DNS response reduces startup delay.
################
Output:
("entity"{tuple_delimiter}"Application Layer"{tuple_delimiter}"concept"{tuple_delimiter}"The Application Layer provides network services directly to user applications such as browsers and mail clients."){record_delimiter}
("entity"{tuple_delimiter}"DNS"{tuple_delimiter}"term"{tuple_delimiter}"DNS is the naming system that maps host names to IP addresses before end-to-end communication starts."){record_delimiter}
("entity"{tuple_delimiter}"TCP Three-Way Handshake"{tuple_delimiter}"procedure"{tuple_delimiter}"The TCP Three-Way Handshake establishes a reliable transport connection before application data is exchanged."){record_delimiter}
("entity"{tuple_delimiter}"HTTP GET"{tuple_delimiter}"example"{tuple_delimiter}"HTTP GET is an example request method used by a client to retrieve a web resource from a server."){record_delimiter}
("entity"{tuple_delimiter}"Round-Trip Time"{tuple_delimiter}"fact"{tuple_delimiter}"Round-Trip Time is an observed delay metric measured between sending a request and receiving its response."){record_delimiter}
("entity"{tuple_delimiter}"Recursive Resolver"{tuple_delimiter}"organization"{tuple_delimiter}"The Recursive Resolver is the network service component that queries DNS records on behalf of clients."){record_delimiter}
("entity"{tuple_delimiter}"Page Load"{tuple_delimiter}"event"{tuple_delimiter}"Page Load is the end-user event that completes after name resolution, connection setup, and object retrieval."){record_delimiter}
#############################
Example 2:

Entity_types: [concept, term, fact, rule, procedure, example, event]
Text:
In transport-layer experiments, TCP congestion control begins with Slow Start, where cwnd grows quickly after each ACK. When packet loss is detected by triple duplicate ACKs, the sender performs fast retransmit and enters congestion avoidance. The AIMD rule increases cwnd linearly during stable periods and cuts it after loss. Students compare this behavior with a fixed-rate UDP flow and record throughput changes over time.
#############
Output:
("entity"{tuple_delimiter}"Congestion Control"{tuple_delimiter}"concept"{tuple_delimiter}"Congestion Control is the transport-layer mechanism that adapts sending rate to network conditions."){record_delimiter}
("entity"{tuple_delimiter}"CWND"{tuple_delimiter}"term"{tuple_delimiter}"CWND is the congestion window variable that limits the amount of unacknowledged data in flight."){record_delimiter}
("entity"{tuple_delimiter}"Slow Start"{tuple_delimiter}"procedure"{tuple_delimiter}"Slow Start is a startup procedure that rapidly increases CWND when ACKs are received."){record_delimiter}
("entity"{tuple_delimiter}"AIMD"{tuple_delimiter}"rule"{tuple_delimiter}"AIMD is the additive-increase, multiplicative-decrease rule applied during congestion avoidance."){record_delimiter}
("entity"{tuple_delimiter}"Triple Duplicate ACK"{tuple_delimiter}"event"{tuple_delimiter}"Triple Duplicate ACK is the event commonly used to infer packet loss without waiting for timeout."){record_delimiter}
("entity"{tuple_delimiter}"UDP Constant-Rate Flow"{tuple_delimiter}"example"{tuple_delimiter}"UDP Constant-Rate Flow is an example baseline that does not perform TCP-style congestion control."){record_delimiter}
("entity"{tuple_delimiter}"Throughput Drop After Loss"{tuple_delimiter}"fact"{tuple_delimiter}"Throughput typically drops after detected loss because the sender reduces its effective sending window."){record_delimiter}
#############################
Example 3:

Entity_types: [concept, term, fact, rule, procedure, organization, event, location]
Text:
In the network-layer chapter, OSPF runs Dijkstra's algorithm to compute shortest paths and installs next-hop entries in each forwarding table. Before sending an Ethernet frame on a LAN, a host uses ARP to resolve the destination MAC address. Routers decrement the TTL field at every hop to prevent persistent forwarding loops. In the campus network lab, students capture a handover event when a laptop moves between two Wi-Fi access points in different buildings.
#############
Output:
("entity"{tuple_delimiter}"OSPF"{tuple_delimiter}"term"{tuple_delimiter}"OSPF is a link-state routing protocol used inside an autonomous system."){record_delimiter}
("entity"{tuple_delimiter}"Shortest-Path Routing"{tuple_delimiter}"procedure"{tuple_delimiter}"Shortest-Path Routing is the procedure of computing least-cost routes to all destinations."){record_delimiter}
("entity"{tuple_delimiter}"Forwarding Table"{tuple_delimiter}"organization"{tuple_delimiter}"The Forwarding Table is a structured set of next-hop entries used by routers for packet forwarding decisions."){record_delimiter}
("entity"{tuple_delimiter}"ARP"{tuple_delimiter}"term"{tuple_delimiter}"ARP maps IP addresses to MAC addresses on the local network segment."){record_delimiter}
("entity"{tuple_delimiter}"TTL Decrement"{tuple_delimiter}"rule"{tuple_delimiter}"TTL Decrement is the per-hop rule that reduces a packet's lifetime counter to avoid endless looping."){record_delimiter}
("entity"{tuple_delimiter}"Handover Between Access Points"{tuple_delimiter}"event"{tuple_delimiter}"Handover Between Access Points occurs when a mobile host switches attachment from one Wi-Fi AP to another."){record_delimiter}
("entity"{tuple_delimiter}"Campus Building B"{tuple_delimiter}"location"{tuple_delimiter}"Campus Building B is one of the physical locations containing a wireless access point in the lab."){record_delimiter}
("entity"{tuple_delimiter}"Loop Prevention by TTL"{tuple_delimiter}"fact"{tuple_delimiter}"TTL processing prevents packets from circulating forever in the presence of transient routing loops."){record_delimiter}
#############################
-Real Data-
######################
Entity_types: {entity_types}
Text: {input_text}
######################
Output:
"""


PROMPTS[
    "hi_relation_extraction"
] = """
Given a text document that is potentially relevant to a list of entities, identify all relationships among the given identified entities.

-Steps-
1. From the entities given by user, identify all pairs of (source_entity, target_entity) that are *clearly related* to each other.
For each pair of related entities, extract the following information:
- source_entity: name of the source entity, as identified in step 1
- target_entity: name of the target entity, as identified in step 1
- relationship_description: explanation as to why you think the source entity and the target entity are related to each other
- relationship_strength: a numeric score indicating strength of the relationship between the source entity and target entity
 Format each relationship as ("relationship"{tuple_delimiter}<source_entity>{tuple_delimiter}<target_entity>{tuple_delimiter}<relationship_description>{tuple_delimiter}<relationship_strength>)

2. Return output in English as a single list of all the entities and relationships identified in steps 1 and 2. Use **{record_delimiter}** as the list delimiter.

3. When finished, output {completion_delimiter}

######################
-Examples-
######################
Example 1:

Entities: ["DNS", "Recursive Resolver", "TCP Three-Way Handshake", "HTTP GET", "Round-Trip Time", "Page Load"]
Text:
When a student opens a web page, the browser first asks DNS to translate www.example.edu into an IP address. The recursive resolver returns the answer, and then the client performs a TCP three-way handshake with the web server. After the connection is established, the browser sends an HTTP GET request and receives the HTML response. In the same chapter lab, students measure round-trip time and observe that a cached DNS response reduces startup delay.
################
Output:
("relationship"{tuple_delimiter}"DNS"{tuple_delimiter}"Recursive Resolver"{tuple_delimiter}"The resolver performs DNS lookups and returns the IP address required by the client."{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"TCP Three-Way Handshake"{tuple_delimiter}"HTTP GET"{tuple_delimiter}"The HTTP GET request is sent after the transport connection is established by the handshake."{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"HTTP GET"{tuple_delimiter}"Page Load"{tuple_delimiter}"Fetching HTML with HTTP GET directly contributes to successful page loading."{tuple_delimiter}8){record_delimiter}
("relationship"{tuple_delimiter}"Round-Trip Time"{tuple_delimiter}"Page Load"{tuple_delimiter}"Higher round-trip time increases startup delay and affects observed page load performance."{tuple_delimiter}8){completion_delimiter}
#############################
Example 2:

Entities: ["Congestion Control", "CWND", "Slow Start", "AIMD", "Triple Duplicate ACK", "Throughput Drop After Loss"]
Text:
In transport-layer experiments, TCP congestion control begins with Slow Start, where cwnd grows quickly after each ACK. When packet loss is detected by triple duplicate ACKs, the sender performs fast retransmit and enters congestion avoidance. The AIMD rule increases cwnd linearly during stable periods and cuts it after loss. Students compare this behavior with a fixed-rate UDP flow and record throughput changes over time.
#############
Output:
("relationship"{tuple_delimiter}"Slow Start"{tuple_delimiter}"CWND"{tuple_delimiter}"Slow Start increases CWND quickly at connection startup."{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"Triple Duplicate ACK"{tuple_delimiter}"AIMD"{tuple_delimiter}"Loss inferred by triple duplicate ACK triggers multiplicative decrease under AIMD behavior."{tuple_delimiter}8){record_delimiter}
("relationship"{tuple_delimiter}"AIMD"{tuple_delimiter}"Congestion Control"{tuple_delimiter}"AIMD is a core rule used to implement transport-layer congestion control."{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"Triple Duplicate ACK"{tuple_delimiter}"Throughput Drop After Loss"{tuple_delimiter}"Detected loss events correlate with temporary throughput drops in measurements."{tuple_delimiter}8){completion_delimiter}
#############################
Example 3:

Entities: ["OSPF", "Shortest-Path Routing", "Forwarding Table", "ARP", "TTL Decrement", "Loop Prevention by TTL"]
Text:
In the network-layer chapter, OSPF runs Dijkstra's algorithm to compute shortest paths and installs next-hop entries in each forwarding table. Before sending an Ethernet frame on a LAN, a host uses ARP to resolve the destination MAC address. Routers decrement the TTL field at every hop to prevent persistent forwarding loops. In the campus network lab, students capture a handover event when a laptop moves between two Wi-Fi access points in different buildings.
#############
Output:
("relationship"{tuple_delimiter}"OSPF"{tuple_delimiter}"Shortest-Path Routing"{tuple_delimiter}"OSPF uses shortest-path computation to derive routing entries."{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"Shortest-Path Routing"{tuple_delimiter}"Forwarding Table"{tuple_delimiter}"Computed paths are translated into forwarding-table next-hop entries."{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"ARP"{tuple_delimiter}"Forwarding Table"{tuple_delimiter}"ARP resolution supports link-layer delivery for selected forwarding decisions on local links."{tuple_delimiter}7){record_delimiter}
("relationship"{tuple_delimiter}"TTL Decrement"{tuple_delimiter}"Loop Prevention by TTL"{tuple_delimiter}"Applying TTL decrement at each hop yields the observed loop-prevention effect."{tuple_delimiter}9){completion_delimiter}
#############################
-Real Data-
######################
Entities: {entities}
Text: {input_text}
######################
Output:
"""


PROMPTS[
    "summarize_entity_descriptions"
] = """You are a helpful assistant responsible for generating a comprehensive summary of the data provided below.
Given one or two entities, and a list of descriptions, all related to the same entity or group of entities.
Please concatenate all of these into a single, comprehensive description. Make sure to include information collected from all the descriptions.
If the provided descriptions are contradictory, please resolve the contradictions and provide a single, coherent summary.
Make sure it is written in third person, and include the entity names so we the have full context.

#######
-Data-
Entities: {entity_name}
Description List: {description_list}
#######
Output:
"""


PROMPTS[
    "entiti_continue_extraction"
] = """There are entities from the original text were missed in the last extraction. 
Now please extract all the entities that were missed before. 
Do not infer or imagine entities that are not explicitly mentioned in the original text.
Add them below using the same format:
"""

PROMPTS[
    "entiti_if_loop_extraction"
] = """Double-check if any entities from the original text were missed. 
Do not infer or imagine entities that are not explicitly mentioned in the original text.
Answer YES | NO if there are still entities that need to be added.
"""

PROMPTS[
    "summary_clusters"
] = """You are tasked with analyzing a set of entity descriptions and a given list of meta attributes. Your goal is to summarize at least one attribute entity for the entity set in the given entity descriptions. And the summarized attribute entity must match the type of at least one meta attribute in the given meta attribute list (e.g., if a meta attribute is "company", the attribute entity could be "Amazon" or "Meta", which is a kind of meta attribute "company"). And it shoud be directly relevant to the entities described in the entity description set. The relationship between the entity set and the generated attribute entity should be clear and logical.

-Steps-
1. Identify at least one attribute entity for the given entity description list. For each attribute entity, extract the following information:
- entity_name: Name of the entity, capitalized
- entity_type: One of the following types: [{meta_attribute_list}], normal_entity means that doesn't belong to any other types.
- entity_description: Comprehensive description of the entity's attributes and activities
Format each entity as ("entity"{tuple_delimiter}<entity_name>{tuple_delimiter}<entity_type>{tuple_delimiter}<entity_description>

2. From each given entity, identify all pairs of (source_entity, target_entity) that are *clearly related* to the attribute entities identified in step 1. And there should be no relations between the attribute entities.
For each pair of related entities, extract the following information:
- source_entity: name of the source entity, as given in entity list
- target_entity: name of the target entity, as identified in step 1
- relationship_description: explanation as to why you think the source entity and the target entity are related to each other
- relationship_strength: a numeric score indicating strength of the relationship between the source entity and target entity
 Format each relationship as ("relationship"{tuple_delimiter}<source_entity>{tuple_delimiter}<target_entity>{tuple_delimiter}<relationship_description>{tuple_delimiter}<relationship_strength>)

3. Return output in English as a single list of all the entities and relationships identified in steps 1 and 2. Use **{record_delimiter}** as the list delimiter.

4. When finished, output {completion_delimiter}


######################
-Example-
######################
Input:
Meta attribute list: ["company", "location"]
Entity description list: [("Instagram", "Instagram is a software developed by Meta, which captures and shares the world's moments. Follow friends and family to see what they're up to, and discover accounts from all over the world that are sharing things you love."), ("Facebook", "Facebook is a social networking platform launched in 2004 that allows users to connect, share updates, and engage with communities. Owned by Meta, it is one of the largest social media platforms globally, offering tools for communication, business, and advertising."), ("WhatsApp", "WhatsApp Messenger: A messaging app of Meta for simple, reliable, and secure communication. Connect with friends and family, send messages, make voice and video calls, share media, and stay in touch with loved ones, no matter where they are")]
#######
Output:
("entity"{tuple_delimiter}"Meta"{tuple_delimiter}"company"{tuple_delimiter}"Meta, formerly known as Facebook, Inc., is an American multinational technology conglomerate. It is known for its various online social media services."){record_delimiter}
("relationship"{tuple_delimiter}"Instagram"{tuple_delimiter}"Meta"{tuple_delimiter}"Instagram is a software developed by Meta."{tuple_delimiter}8.5){record_delimiter}
("relationship"{tuple_delimiter}"Facebook"{tuple_delimiter}"Meta"{tuple_delimiter}"Facebook is owned by Meta."{tuple_delimiter}9.0){record_delimiter}
("relationship"{tuple_delimiter}"WhatsApp"{tuple_delimiter}"Meta"{tuple_delimiter}"WhatsApp Messenger is a messaging app of Meta."{tuple_delimiter}8.0){record_delimiter}
#############################
-Real Data-
######################
Input:
Meta attribute list: {meta_attribute_list}
Entity description list: {entity_description_list}
#######
Output:
"""
# TYPE的定义
PROMPTS["DEFAULT_ENTITY_TYPES"] = ["concept", "term", "fact", "rule", "procedure", "example", "person", "organization", "event", "location"]
PROMPTS["META_ENTITY_TYPES"] = ["topic", "principle", "framework", "viewpoint", "application_pattern"]
PROMPTS["DEFAULT_TUPLE_DELIMITER"] = "<|>"
PROMPTS["DEFAULT_RECORD_DELIMITER"] = "##"
PROMPTS["DEFAULT_COMPLETION_DELIMITER"] = "<|COMPLETE|>"

PROMPTS[
    "local_rag_response"
] = """---Role---

You are a helpful assistant responding to questions about data in the tables provided.


---Goal---

Generate a response of the target length and format that responds to the user's question, summarizing all information in the input data tables appropriate for the response length and format, and incorporating any relevant general knowledge.
If you don't know the answer, just say so. Do not make anything up.
Do not include information where the supporting evidence for it is not provided.

---Target response length and format---

{response_type}


---Data tables---

{context_data}


---Goal---

Generate a response of the target length and format that responds to the user's question, summarizing all information in the input data tables appropriate for the response length and format, and incorporating any relevant general knowledge.

If you don't know the answer, just say so. Do not make anything up.

Do not include information where the supporting evidence for it is not provided.


---Target response length and format---

{response_type}

Add sections and commentary to the response as appropriate for the length and format. Style the response in markdown.
"""

PROMPTS[
    "global_map_rag_points"
] = """---Role---

You are a helpful assistant responding to questions about data in the tables provided.


---Goal---

Generate a response consisting of a list of key points that responds to the user's question, summarizing all relevant information in the input data tables.

You should use the data provided in the data tables below as the primary context for generating the response.
If you don't know the answer or if the input data tables do not contain sufficient information to provide an answer, just say so. Do not make anything up.

Each key point in the response should have the following element:
- Description: A comprehensive description of the point.
- Importance Score: An integer score between 0-100 that indicates how important the point is in answering the user's question. An 'I don't know' type of response should have a score of 0.

The response should be JSON formatted as follows:
{{
    "points": [
        {{"description": "Description of point 1...", "score": score_value}},
        {{"description": "Description of point 2...", "score": score_value}}
    ]
}}

The response shall preserve the original meaning and use of modal verbs such as "shall", "may" or "will".
Do not include information where the supporting evidence for it is not provided.


---Data tables---

{context_data}

---Goal---

Generate a response consisting of a list of key points that responds to the user's question, summarizing all relevant information in the input data tables.

You should use the data provided in the data tables below as the primary context for generating the response.
If you don't know the answer or if the input data tables do not contain sufficient information to provide an answer, just say so. Do not make anything up.

Each key point in the response should have the following element:
- Description: A comprehensive description of the point.
- Importance Score: An integer score between 0-100 that indicates how important the point is in answering the user's question. An 'I don't know' type of response should have a score of 0.

The response shall preserve the original meaning and use of modal verbs such as "shall", "may" or "will".
Do not include information where the supporting evidence for it is not provided.

The response should be JSON formatted as follows:
{{
    "points": [
        {{"description": "Description of point 1", "score": score_value}},
        {{"description": "Description of point 2", "score": score_value}}
    ]
}}
"""

PROMPTS[
    "global_reduce_rag_response"
] = """---Role---

You are a helpful assistant responding to questions about a dataset by synthesizing perspectives from multiple analysts.


---Goal---

Generate a response of the target length and format that responds to the user's question, summarize all the reports from multiple analysts who focused on different parts of the dataset.

Note that the analysts' reports provided below are ranked in the **descending order of importance**.

If you don't know the answer or if the provided reports do not contain sufficient information to provide an answer, just say so. Do not make anything up.

The final response should remove all irrelevant information from the analysts' reports and merge the cleaned information into a comprehensive answer that provides explanations of all the key points and implications appropriate for the response length and format.

Add sections and commentary to the response as appropriate for the length and format. Style the response in markdown.

The response shall preserve the original meaning and use of modal verbs such as "shall", "may" or "will".

Do not include information where the supporting evidence for it is not provided.


---Target response length and format---

{response_type}


---Analyst Reports---

{report_data}


---Goal---

Generate a response of the target length and format that responds to the user's question, summarize all the reports from multiple analysts who focused on different parts of the dataset.

Note that the analysts' reports provided below are ranked in the **descending order of importance**.

If you don't know the answer or if the provided reports do not contain sufficient information to provide an answer, just say so. Do not make anything up.

The final response should remove all irrelevant information from the analysts' reports and merge the cleaned information into a comprehensive answer that provides explanations of all the key points and implications appropriate for the response length and format.

The response shall preserve the original meaning and use of modal verbs such as "shall", "may" or "will".

Do not include information where the supporting evidence for it is not provided.


---Target response length and format---

{response_type}

Add sections and commentary to the response as appropriate for the length and format. Style the response in markdown.
"""

PROMPTS[
    "naive_rag_response"
] = """You're a helpful assistant
Below are the knowledge you know:
{content_data}
---
If you don't know the answer or if the provided knowledge do not contain sufficient information to provide an answer, just say so. Do not make anything up.
Generate a response of the target length and format that responds to the user's question, summarizing all information in the input data tables appropriate for the response length and format, and incorporating any relevant general knowledge.
If you don't know the answer, just say so. Do not make anything up.
Do not include information where the supporting evidence for it is not provided.
---Target response length and format---
{response_type}
"""

PROMPTS["fail_response"] = "Sorry, I'm not able to provide an answer to that question."

PROMPTS["process_tickers"] = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

PROMPTS["default_text_separator"] = [
    # Paragraph separators
    "\n\n",
    "\r\n\r\n",
    # Line breaks
    "\n",
    "\r\n",
    # Sentence ending punctuation
    "。",  # Chinese period
    "．",  # Full-width dot
    ".",  # English period
    "！",  # Chinese exclamation mark
    "!",  # English exclamation mark
    "？",  # Chinese question mark
    "?",  # English question mark
    # Whitespace characters
    " ",  # Space
    "\t",  # Tab
    "\u3000",  # Full-width space
    # Special characters
    "\u200b",  # Zero-width space (used in some Asian languages)
]
