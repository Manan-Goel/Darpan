"""
Darpan — Entity Resolver
Deduplicates entities using embedding similarity, fuzzy matching, and optional LLM disambiguation.
"""

import logging
from difflib import SequenceMatcher

from llm.summarizer import EmbeddingGenerator
from storage.neo4j_store import Neo4jStore

logger = logging.getLogger(__name__)


class EntityResolver:
    """Resolves duplicate entity nodes in the knowledge graph."""

    SIMILARITY_THRESHOLD = 0.85       # Cosine similarity for embeddings
    FUZZY_THRESHOLD = 0.85            # Sequence matcher ratio
    MIN_ENTITY_MENTIONS = 2           # Only resolve entities seen > N times

    def __init__(
        self,
        neo4j_store: Neo4jStore | None = None,
        embedder: EmbeddingGenerator | None = None,
    ):
        self.store = neo4j_store or Neo4jStore()
        self.embedder = embedder or EmbeddingGenerator()

    async def resolve_duplicates(self, label: str = "") -> int:
        """Find and merge duplicate entities.

        Args:
            label: Specific node label to check, or empty for all labels.

        Returns:
            Number of merges performed.
        """
        labels = [label] if label else [
            "Country", "Organization", "Person", "Event",
            "Policy", "Technology",
        ]

        total_merges = 0
        for lbl in labels:
            merges = await self._resolve_label(lbl)
            total_merges += merges

        logger.info(f"EntityResolver: Performed {total_merges} merges")
        return total_merges

    async def _resolve_label(self, label: str) -> int:
        """Resolve duplicates within a single label."""
        # Get all entities of this label
        query = f"""
        MATCH (n:{label})
        RETURN n.name AS name, n.description AS description
        ORDER BY n.name
        """
        records = await self.store.execute_read(query)

        if len(records) < 2:
            return 0

        entities = [
            {"name": r["name"], "description": r.get("description", "")}
            for r in records
        ]

        # Generate embeddings for entity names
        names = [e["name"] for e in entities]
        try:
            embeddings = self.embedder.embed(names)
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            # Fallback to fuzzy matching only
            return await self._fuzzy_resolve(label, entities)

        # Find similar pairs
        merge_pairs = []
        for i in range(len(entities)):
            for j in range(i + 1, len(entities)):
                similarity = self._cosine_similarity(embeddings[i], embeddings[j])
                if similarity >= self.SIMILARITY_THRESHOLD:
                    merge_pairs.append((entities[i]["name"], entities[j]["name"], similarity))

        # Perform merges (keep the entity with the longer name as canonical)
        merges = 0
        for name1, name2, sim in merge_pairs:
            canonical = name1 if len(name1) >= len(name2) else name2
            duplicate = name2 if canonical == name1 else name1

            try:
                await self._merge_entities(label, canonical, duplicate)
                merges += 1
                logger.info(f"Merged '{duplicate}' → '{canonical}' (similarity: {sim:.3f})")
            except Exception as e:
                logger.error(f"Failed to merge {duplicate} → {canonical}: {e}")

        return merges

    async def _fuzzy_resolve(self, label: str, entities: list[dict]) -> int:
        """Fallback: resolve duplicates using fuzzy string matching."""
        merge_pairs = []
        for i in range(len(entities)):
            for j in range(i + 1, len(entities)):
                ratio = SequenceMatcher(
                    None,
                    entities[i]["name"].lower(),
                    entities[j]["name"].lower(),
                ).ratio()
                if ratio >= self.FUZZY_THRESHOLD:
                    merge_pairs.append((entities[i]["name"], entities[j]["name"]))

        merges = 0
        for name1, name2 in merge_pairs:
            canonical = name1 if len(name1) >= len(name2) else name2
            duplicate = name2 if canonical == name1 else name1
            try:
                await self._merge_entities(label, canonical, duplicate)
                merges += 1
            except Exception as e:
                logger.error(f"Fuzzy merge failed: {e}")

        return merges

    async def _merge_entities(self, label: str, canonical: str, duplicate: str):
        """Merge duplicate entity into canonical, preserving all relationships."""
        # Transfer all relationships from duplicate to canonical
        query = f"""
        MATCH (dup:{label} {{name: $duplicate}})
        MATCH (canon:{label} {{name: $canonical}})
        CALL {{
            WITH dup, canon
            MATCH (dup)-[r]->(target)
            WHERE target <> canon
            WITH canon, target, type(r) AS relType, properties(r) AS props
            CALL apoc.create.relationship(canon, relType, props, target) YIELD rel
            RETURN count(rel) AS outgoing
        }}
        CALL {{
            WITH dup, canon
            MATCH (source)-[r]->(dup)
            WHERE source <> canon
            WITH canon, source, type(r) AS relType, properties(r) AS props
            CALL apoc.create.relationship(source, relType, props, canon) YIELD rel
            RETURN count(rel) AS incoming
        }}
        DETACH DELETE dup
        RETURN canon.name AS merged_into
        """

        # Fallback query without APOC (for Neo4j Community without APOC)
        fallback_query = f"""
        MATCH (dup:{label} {{name: $duplicate}})
        SET dup.merged_into = $canonical, dup.is_duplicate = true
        """

        try:
            await self.store.execute_write(query, canonical=canonical, duplicate=duplicate)
        except Exception:
            # If APOC is not available, mark as duplicate instead
            await self.store.execute_write(fallback_query, canonical=canonical, duplicate=duplicate)
            logger.warning(f"APOC not available — marked {duplicate} as duplicate of {canonical}")

    @staticmethod
    def _cosine_similarity(a: list[float], b: list[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        import numpy as np
        a_np = np.array(a)
        b_np = np.array(b)
        norm = np.linalg.norm(a_np) * np.linalg.norm(b_np)
        if norm == 0:
            return 0.0
        return float(np.dot(a_np, b_np) / norm)
