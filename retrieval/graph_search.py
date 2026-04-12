"""
Darpan — Graph Search
Entity-based graph traversal using Neo4j.
"""

import logging

from storage.neo4j_store import Neo4jStore
from graph.queries import (
    SEARCH_ENTITIES,
    GET_ENTITY_NEIGHBORS,
    GET_SUBGRAPH,
    MULTI_HOP_QUERY,
    MOST_CONNECTED_ENTITIES,
)

logger = logging.getLogger(__name__)


class GraphSearch:
    """Graph-based retrieval using Neo4j queries."""

    def __init__(self, neo4j_store: Neo4jStore | None = None):
        self.store = neo4j_store or Neo4jStore()

    async def search_entities(self, query: str, limit: int = 10) -> list[dict]:
        """Full-text search for entities in the graph."""
        try:
            results = await self.store.execute_read(
                SEARCH_ENTITIES, search_term=query, limit=limit
            )
            return results
        except Exception as e:
            logger.error(f"Entity search failed: {e}")
            return []

    async def get_neighbors(self, entity_name: str, limit: int = 20) -> list[dict]:
        """Get all directly connected entities."""
        try:
            results = await self.store.execute_read(
                GET_ENTITY_NEIGHBORS, name=entity_name, limit=limit
            )
            return results
        except Exception as e:
            logger.error(f"Neighbor search failed for {entity_name}: {e}")
            return []

    async def get_subgraph(self, entity_name: str, depth: int = 2, limit: int = 50) -> list[dict]:
        """Get a subgraph centered on an entity up to N hops."""
        # Dynamically set depth in query
        query = GET_SUBGRAPH.replace("{depth}", str(depth))
        try:
            results = await self.store.execute_read(
                query, name=entity_name, limit=limit
            )
            return results
        except Exception as e:
            logger.error(f"Subgraph extraction failed for {entity_name}: {e}")
            return []

    async def find_path(
        self, entity1: str, entity2: str, max_hops: int = 3, limit: int = 5
    ) -> list[dict]:
        """Find paths between two entities."""
        query = MULTI_HOP_QUERY.replace("{max_hops}", str(max_hops))
        try:
            results = await self.store.execute_read(
                query, start_entity=entity1, end_entity=entity2, limit=limit
            )
            return results
        except Exception as e:
            logger.error(f"Path finding failed ({entity1} → {entity2}): {e}")
            return []

    async def get_most_connected(self, limit: int = 20) -> list[dict]:
        """Get the most connected entities in the graph."""
        try:
            results = await self.store.execute_read(
                MOST_CONNECTED_ENTITIES, limit=limit
            )
            return results
        except Exception as e:
            logger.error(f"Most connected query failed: {e}")
            return []

    def format_graph_context(self, results: list[dict]) -> str:
        """Format graph query results into a text context for the LLM."""
        if not results:
            return "No graph data available."

        lines = []
        for r in results:
            source = r.get("source", r.get("name", ""))
            rel = r.get("relationship", "")
            target = r.get("target", r.get("neighbor_name", ""))
            conf = r.get("confidence", "")

            if source and rel and target:
                conf_str = f" (confidence: {conf:.2f})" if isinstance(conf, (int, float)) else ""
                lines.append(f"  {source} --[{rel}]--> {target}{conf_str}")
            elif source:
                lines.append(f"  Entity: {source} ({r.get('type', '')})")

        return "Graph relationships:\n" + "\n".join(lines)
