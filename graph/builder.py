"""
Darpan — Knowledge Graph Builder
Converts extracted entities and triples into Neo4j graph operations.
"""

import logging
from datetime import datetime, timezone

from llm.extractor import Entity, Triple, ExtractionResult
from storage.neo4j_store import Neo4jStore

logger = logging.getLogger(__name__)


class GraphBuilder:
    """Builds the knowledge graph from extraction results."""

    def __init__(self, neo4j_store: Neo4jStore | None = None):
        self.store = neo4j_store or Neo4jStore()

    async def build_from_extraction(
        self,
        result: ExtractionResult,
        doc_id: str = "",
        timestamp: datetime | None = None,
    ) -> dict:
        """Insert extraction results into the knowledge graph.

        Returns a summary dict with counts of nodes/relationships created.
        """
        timestamp = timestamp or datetime.now(tz=timezone.utc)
        stats = {"nodes_created": 0, "relationships_created": 0}

        # Step 1: Create/merge entity nodes
        for entity in result.entities:
            try:
                await self._upsert_entity(entity, timestamp)
                stats["nodes_created"] += 1
            except Exception as e:
                logger.error(f"Failed to upsert entity {entity.name}: {e}")

        # Step 2: Create relationships from triples
        for triple in result.triples:
            try:
                await self._create_relationship(triple, doc_id, timestamp)
                stats["relationships_created"] += 1
            except Exception as e:
                logger.error(f"Failed to create relationship {triple}: {e}")

        # Step 3: Link entities to source document
        if doc_id and result.source_chunk_id:
            await self._link_to_source(result.entities, result.source_chunk_id, doc_id)

        logger.info(
            f"GraphBuilder: Created {stats['nodes_created']} nodes, "
            f"{stats['relationships_created']} relationships"
        )
        return stats

    async def _upsert_entity(self, entity: Entity, timestamp: datetime):
        """Create or update an entity node using MERGE."""
        label = entity.type  # Already validated against allowed types

        query = f"""
        MERGE (n:{label} {{name: $name}})
        ON CREATE SET
            n.description = $description,
            n.created_at = $timestamp,
            n.updated_at = $timestamp,
            n.mention_count = 1
        ON MATCH SET
            n.description = CASE
                WHEN size(n.description) < size($description) THEN $description
                ELSE n.description
            END,
            n.updated_at = $timestamp,
            n.mention_count = COALESCE(n.mention_count, 0) + 1
        """

        await self.store.execute_write(
            query,
            name=entity.name,
            description=entity.description,
            timestamp=timestamp.isoformat(),
        )

    async def _create_relationship(
        self, triple: Triple, doc_id: str, timestamp: datetime
    ):
        """Create a relationship between two entities."""
        rel_type = triple.relationship.upper()

        # We need to find the entities first regardless of their label
        query = f"""
        MATCH (a {{name: $entity1}})
        MATCH (b {{name: $entity2}})
        MERGE (a)-[r:{rel_type}]->(b)
        ON CREATE SET
            r.confidence = $confidence,
            r.evidence = $evidence,
            r.created_at = $timestamp,
            r.source_doc = $doc_id,
            r.occurrence_count = 1
        ON MATCH SET
            r.confidence = CASE
                WHEN $confidence > r.confidence THEN $confidence
                ELSE r.confidence
            END,
            r.updated_at = $timestamp,
            r.occurrence_count = COALESCE(r.occurrence_count, 0) + 1
        """

        await self.store.execute_write(
            query,
            entity1=triple.entity1,
            entity2=triple.entity2,
            confidence=triple.confidence,
            evidence=triple.evidence[:500],
            timestamp=timestamp.isoformat(),
            doc_id=doc_id,
        )

    async def _link_to_source(
        self, entities: list[Entity], chunk_id: str, doc_id: str
    ):
        """Link entities to their source chunk/document."""
        for entity in entities:
            query = """
            MATCH (e {name: $entity_name})
            MERGE (c:Chunk {chunk_id: $chunk_id})
            ON CREATE SET c.doc_id = $doc_id
            MERGE (e)-[:MENTIONED_IN]->(c)
            """
            try:
                await self.store.execute_write(
                    query,
                    entity_name=entity.name,
                    chunk_id=chunk_id,
                    doc_id=doc_id,
                )
            except Exception as e:
                logger.warning(f"Failed to link {entity.name} to {chunk_id}: {e}")

    async def store_document(self, doc_id: str, title: str, source: str,
                              url: str, domain: str, summary: str,
                              timestamp: datetime):
        """Store a document node in the graph."""
        query = """
        MERGE (d:Document {doc_id: $doc_id})
        ON CREATE SET
            d.title = $title,
            d.source = $source,
            d.url = $url,
            d.domain = $domain,
            d.summary = $summary,
            d.timestamp = $timestamp
        """
        await self.store.execute_write(
            query,
            doc_id=doc_id,
            title=title,
            source=source,
            url=url,
            domain=domain,
            summary=summary,
            timestamp=timestamp.isoformat(),
        )
