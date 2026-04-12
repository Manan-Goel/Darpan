"""
Darpan — Neo4j Knowledge Graph Schema
Defines the ontology: node labels, relationship types, indexes, and constraints.
"""

import logging
from neo4j import AsyncGraphDatabase

from config.settings import settings

logger = logging.getLogger(__name__)

# ── Node Labels ────────────────────────────────────────────────────

NODE_LABELS = [
    "Country",
    "Organization",
    "Person",
    "Event",
    "Policy",
    "Technology",
    "Indicator",
    "Document",
    "Chunk",
]

# ── Relationship Types ─────────────────────────────────────────────

RELATIONSHIP_TYPES = [
    "AFFECTS",
    "TRADES_WITH",
    "CONFLICTS_WITH",
    "DEPENDS_ON",
    "INFLUENCES",
    "SANCTIONS",
    "ALLIED_WITH",
    "COMPETES_WITH",
    "FUNDS",
    "REGULATES",
    "MENTIONED_IN",
    "EXTRACTED_FROM",
    "PART_OF",
]

# ── Schema Initialization Queries ──────────────────────────────────

SCHEMA_QUERIES = [
    # Constraints (unique names per label)
    "CREATE CONSTRAINT IF NOT EXISTS FOR (c:Country) REQUIRE c.name IS UNIQUE",
    "CREATE CONSTRAINT IF NOT EXISTS FOR (o:Organization) REQUIRE o.name IS UNIQUE",
    "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Person) REQUIRE p.name IS UNIQUE",
    "CREATE CONSTRAINT IF NOT EXISTS FOR (t:Technology) REQUIRE t.name IS UNIQUE",
    "CREATE CONSTRAINT IF NOT EXISTS FOR (d:Document) REQUIRE d.doc_id IS UNIQUE",
    "CREATE CONSTRAINT IF NOT EXISTS FOR (ch:Chunk) REQUIRE ch.chunk_id IS UNIQUE",

    # Indexes for faster lookups
    "CREATE INDEX IF NOT EXISTS FOR (e:Event) ON (e.name)",
    "CREATE INDEX IF NOT EXISTS FOR (e:Event) ON (e.date)",
    "CREATE INDEX IF NOT EXISTS FOR (p:Policy) ON (p.name)",
    "CREATE INDEX IF NOT EXISTS FOR (i:Indicator) ON (i.name)",
    "CREATE INDEX IF NOT EXISTS FOR (i:Indicator) ON (i.date)",
    "CREATE INDEX IF NOT EXISTS FOR (d:Document) ON (d.domain)",
    "CREATE INDEX IF NOT EXISTS FOR (d:Document) ON (d.timestamp)",

    # Full-text search index for entity names
    """CREATE FULLTEXT INDEX entityNameIndex IF NOT EXISTS
       FOR (n:Country|Organization|Person|Event|Policy|Technology|Indicator)
       ON EACH [n.name, n.description]""",
]


async def initialize_schema(uri: str | None = None, user: str | None = None, password: str | None = None):
    """Initialize the Neo4j schema with constraints and indexes."""
    uri = uri or settings.neo4j_uri
    user = user or settings.neo4j_user
    password = password or settings.neo4j_password

    driver = AsyncGraphDatabase.driver(uri, auth=(user, password))

    try:
        async with driver.session() as session:
            for query in SCHEMA_QUERIES:
                try:
                    await session.run(query)
                    logger.debug(f"Schema: Executed: {query[:60]}...")
                except Exception as e:
                    logger.warning(f"Schema query skipped: {e}")
        logger.info("Neo4j schema initialized successfully")
    finally:
        await driver.close()
