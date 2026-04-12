"""
Darpan — Neo4j Store
Connection management and query execution wrapper for Neo4j.
"""

import logging
from typing import Any

from neo4j import AsyncGraphDatabase

from config.settings import settings

logger = logging.getLogger(__name__)


class Neo4jStore:
    """Manages Neo4j connections and provides query execution helpers."""

    def __init__(
        self,
        uri: str | None = None,
        user: str | None = None,
        password: str | None = None,
    ):
        self.uri = uri or settings.neo4j_uri
        self.user = user or settings.neo4j_user
        self.password = password or settings.neo4j_password
        self._driver = None

    async def connect(self):
        """Initialize the Neo4j driver."""
        if self._driver is None:
            self._driver = AsyncGraphDatabase.driver(
                self.uri, auth=(self.user, self.password)
            )
            # Test connection
            async with self._driver.session() as session:
                result = await session.run("RETURN 1 AS test")
                await result.single()
            logger.info(f"Connected to Neo4j at {self.uri}")

    async def close(self):
        """Close the Neo4j driver."""
        if self._driver:
            await self._driver.close()
            self._driver = None
            logger.info("Neo4j connection closed")

    def _get_driver(self):
        if self._driver is None:
            self._driver = AsyncGraphDatabase.driver(
                self.uri, auth=(self.user, self.password)
            )
        return self._driver

    async def execute_read(self, cypher_query: str, **params) -> list[dict]:
        """Execute a read query and return results as list of dicts."""
        driver = self._get_driver()
        async with driver.session() as session:
            result = await session.run(cypher_query, **params)
            records = await result.data()
            return records

    async def execute_write(self, cypher_query: str, **params) -> Any:
        """Execute a write query."""
        driver = self._get_driver()
        async with driver.session() as session:
            result = await session.run(cypher_query, **params)
            summary = await result.consume()
            return summary

    async def is_available(self) -> bool:
        """Check if Neo4j is accessible."""
        try:
            await self.connect()
            return True
        except Exception as e:
            logger.warning(f"Neo4j unavailable: {e}")
            return False

    async def get_stats(self) -> dict:
        """Get basic graph statistics."""
        try:
            node_count = await self.execute_read("MATCH (n) RETURN count(n) AS count")
            rel_count = await self.execute_read("MATCH ()-[r]->() RETURN count(r) AS count")
            return {
                "nodes": node_count[0]["count"] if node_count else 0,
                "relationships": rel_count[0]["count"] if rel_count else 0,
            }
        except Exception:
            return {"nodes": 0, "relationships": 0}
