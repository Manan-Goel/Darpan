"""
Darpan — Graph Signal Analyzer
Detects structural patterns and signals in the knowledge graph.
"""

import logging

from storage.neo4j_store import Neo4jStore

logger = logging.getLogger(__name__)


class GraphSignalAnalyzer:
    """Analyzes graph structure for signals and patterns."""

    def __init__(self, neo4j_store: Neo4jStore | None = None):
        self.store = neo4j_store or Neo4jStore()

    async def detect_conflict_clusters(self) -> list[dict]:
        """Find clusters of conflict relationships."""
        query = """
        MATCH (a)-[r:CONFLICTS_WITH]-(b)
        WITH a, collect(DISTINCT b.name) AS adversaries, count(r) AS intensity
        WHERE intensity >= 2
        RETURN a.name AS entity, labels(a)[0] AS type,
               adversaries, intensity
        ORDER BY intensity DESC
        LIMIT 10
        """
        try:
            return await self.store.execute_read(query)
        except Exception as e:
            logger.error(f"Conflict cluster detection failed: {e}")
            return []

    async def detect_influence_hubs(self) -> list[dict]:
        """Find entities that are central influence hubs."""
        query = """
        MATCH (n)
        WHERE NOT n:Document AND NOT n:Chunk
        WITH n, labels(n)[0] AS type,
             size([(n)-[:INFLUENCES|AFFECTS]->() | 1]) AS outgoing_influence,
             size([(n)<-[:INFLUENCES|AFFECTS]-() | 1]) AS incoming_influence
        WHERE outgoing_influence + incoming_influence >= 3
        RETURN n.name AS entity, type,
               outgoing_influence, incoming_influence,
               outgoing_influence + incoming_influence AS total_influence
        ORDER BY total_influence DESC
        LIMIT 15
        """
        try:
            return await self.store.execute_read(query)
        except Exception as e:
            logger.error(f"Influence hub detection failed: {e}")
            return []

    async def detect_dependency_risks(self) -> list[dict]:
        """Find entities with high dependency concentrations."""
        query = """
        MATCH (a)-[r:DEPENDS_ON]->(b)
        WITH b, collect(DISTINCT a.name) AS dependents, count(r) AS dependency_count
        WHERE dependency_count >= 2
        RETURN b.name AS critical_entity, labels(b)[0] AS type,
               dependents, dependency_count
        ORDER BY dependency_count DESC
        LIMIT 10
        """
        try:
            return await self.store.execute_read(query)
        except Exception as e:
            logger.error(f"Dependency risk detection failed: {e}")
            return []

    async def detect_emerging_relationships(self, days: int = 7) -> list[dict]:
        """Find recently formed relationships."""
        query = """
        MATCH (a)-[r]->(b)
        WHERE r.created_at IS NOT NULL
          AND NOT type(r) IN ['MENTIONED_IN', 'EXTRACTED_FROM']
        RETURN a.name AS source, type(r) AS relationship, b.name AS target,
               r.created_at AS created, r.confidence AS confidence
        ORDER BY r.created_at DESC
        LIMIT 20
        """
        try:
            return await self.store.execute_read(query)
        except Exception as e:
            logger.error(f"Emerging relationship detection failed: {e}")
            return []

    async def get_crisis_indicators(self) -> dict:
        """Aggregate multiple graph signals into crisis indicators."""
        conflicts = await self.detect_conflict_clusters()
        dependencies = await self.detect_dependency_risks()
        emerging = await self.detect_emerging_relationships()

        # Score overall tension level
        tension_score = min(1.0, (len(conflicts) * 0.3 + len(dependencies) * 0.2) / 3)

        return {
            "tension_score": tension_score,
            "tension_level": (
                "high" if tension_score > 0.7
                else "medium" if tension_score > 0.3
                else "low"
            ),
            "active_conflicts": len(conflicts),
            "dependency_risks": len(dependencies),
            "new_relationships": len(emerging),
            "top_conflicts": conflicts[:3],
            "top_risks": dependencies[:3],
        }
