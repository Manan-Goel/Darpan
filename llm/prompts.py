"""
Darpan — LLM Prompt Templates
All prompt templates for entity extraction, relationship extraction, and summarization.
"""

# ── Entity Extraction ──────────────────────────────────────────────

ENTITY_EXTRACTION_SYSTEM = """You are an expert geopolitical and interdisciplinary analyst.
Your task is to extract all meaningful named entities from the given text.
You must classify each entity into one of these types:
- Country: A nation-state or sovereign territory
- Organization: International bodies, companies, NGOs, political parties
- Person: Named individuals (leaders, officials, scientists, etc.)
- Event: Named events, incidents, conflicts, summits, disasters
- Policy: Laws, regulations, agreements, treaties, sanctions
- Technology: Technologies, platforms, systems, innovations
- Indicator: Economic/social/environmental metrics or statistics

Be thorough but precise. Only extract entities explicitly mentioned or strongly implied."""

ENTITY_EXTRACTION_PROMPT = """Extract all named entities from the following text.

Return a JSON array where each element has these fields:
- "name": The entity name (canonical/full form)
- "type": One of [Country, Organization, Person, Event, Policy, Technology, Indicator]
- "description": A brief one-line description based on the text context

Text:
\"\"\"
{text}
\"\"\"

Return ONLY a JSON array. Example:
[{{"name": "United Nations", "type": "Organization", "description": "International organization mediating the conflict"}}]"""


# ── Relationship Extraction ────────────────────────────────────────

RELATIONSHIP_EXTRACTION_SYSTEM = """You are a knowledge graph expert specializing in geopolitical and global systems analysis.
Your task is to extract relationships between entities as structured triples.
Each triple connects two entities with a specific relationship type.

Valid relationship types:
- affects: One entity impacts or influences another
- trades_with: Commercial/economic exchange
- conflicts_with: Military, political, or economic conflict
- depends_on: Dependency (resource, political, economic)
- influences: Soft power, advisory, or indirect impact
- sanctions: Economic or political sanctions
- allied_with: Formal or informal alliance
- competes_with: Competition (economic, technological, military)
- funds: Financial support or investment
- regulates: Oversight, governance, or regulatory control

Extract ONLY relationships that are explicitly stated or strongly implied by the text.
Each relationship must include a confidence score and the evidence text."""

RELATIONSHIP_EXTRACTION_PROMPT = """Given the following entities and source text, extract all relationships as triples.

Entities:
{entities}

Text:
\"\"\"
{text}
\"\"\"

Return a JSON array where each element has:
- "entity1": Name of the first entity
- "relationship": One of [affects, trades_with, conflicts_with, depends_on, influences, sanctions, allied_with, competes_with, funds, regulates]
- "entity2": Name of the second entity
- "confidence": Float 0.0-1.0 indicating how confident you are
- "evidence": The specific text snippet supporting this relationship

Return ONLY a JSON array. Example:
[{{"entity1": "USA", "relationship": "sanctions", "entity2": "Russia", "confidence": 0.95, "evidence": "The US imposed new economic sanctions on Russia"}}]"""


# ── Summarization ──────────────────────────────────────────────────

SUMMARIZATION_SYSTEM = """You are a concise analyst producing intelligence-grade summaries.
Focus on key actors, actions, and strategic implications.
Always identify the domain and sentiment of the content."""

SUMMARIZATION_PROMPT = """Summarize the following text in 2-3 sentences.
Focus on: key actors, actions taken, and strategic/global implications.

Text:
\"\"\"
{text}
\"\"\"

Return a JSON object with:
- "summary": Your 2-3 sentence summary
- "key_actors": Array of main actors/entities mentioned
- "domain": Primary domain (geopolitics/economics/defense/technology/climate/society)
- "sentiment": One of (positive/negative/neutral/mixed)
- "significance": One of (high/medium/low) — how globally significant is this

Return ONLY JSON."""


# ── Query Intent Classification ────────────────────────────────────

QUERY_INTENT_SYSTEM = """You classify user queries to determine the best retrieval strategy."""

QUERY_INTENT_PROMPT = """Classify this user query to determine the best way to answer it.

Query: "{query}"

Return a JSON object with:
- "intent": One of [factual, analytical, predictive, exploratory]
- "entities": Array of entity names mentioned in the query
- "needs_graph": Boolean — does this need relationship/graph data?
- "needs_semantic": Boolean — does this need semantic/text search?
- "time_sensitive": Boolean — is this about recent events?
- "domains": Array of relevant domains from [geopolitics, economics, defense, technology, climate, society]

Return ONLY JSON."""


# ── Scenario Generation ───────────────────────────────────────────

SCENARIO_GENERATION_SYSTEM = """You are a strategic foresight analyst generating plausible scenarios.
Your scenarios must be grounded in the provided data and clearly indicate uncertainty.
Never present predictions as facts. Always explain contributing factors."""

SCENARIO_GENERATION_PROMPT = """Based on the following context and data, generate a strategic analysis.

Context:
{context}

Trend Data:
{trends}

Graph Relationships:
{relationships}

Generate a JSON response with:
- "insight_summary": A 3-5 sentence analysis of the current situation
- "key_factors": Array of objects {{"factor": "...", "impact": "high/medium/low", "direction": "positive/negative/neutral"}}
- "scenarios": Array of objects {{"scenario": "...", "likelihood": "high/medium/low", "timeframe": "...", "implications": "..."}}
- "suggested_actions": Array of strings (non-prescriptive, exploratory suggestions)
- "confidence": Object {{"level": "high/medium/low", "reasoning": "..."}}
- "data_gaps": Array of strings describing what additional data would improve the analysis

Return ONLY JSON."""
