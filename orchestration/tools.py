"""
Darpan — Orchestration Tools
LangChain-compatible tool definitions for the reasoning agent.
"""

import logging
import json

from llm.client import OllamaClient
from llm.prompts import SCENARIO_GENERATION_SYSTEM, SCENARIO_GENERATION_PROMPT
from retrieval.vector_search import VectorSearch
from retrieval.graph_search import GraphSearch
from retrieval.hybrid import HybridRetriever
from storage.neo4j_store import Neo4jStore

logger = logging.getLogger(__name__)


class DarpanTools:
    """Collection of tools available to the Darpan agent."""

    def __init__(
        self,
        vector_search: VectorSearch | None = None,
        graph_search: GraphSearch | None = None,
        hybrid_retriever: HybridRetriever | None = None,
        llm_client: OllamaClient | None = None,
    ):
        self.vector_search = vector_search or VectorSearch()
        self.graph_search = graph_search or GraphSearch()
        self.hybrid = hybrid_retriever or HybridRetriever()
        self.llm = llm_client or OllamaClient()

    async def semantic_search(self, query: str, top_k: int = 5) -> str:
        """Search for documents semantically similar to the query."""
        results = self.vector_search.search(query, top_k=top_k)
        if not results:
            return "No relevant documents found."

        output = []
        for i, r in enumerate(results):
            output.append(f"[{i+1}] (score: {r.get('score', 0):.3f}) {r.get('text', '')[:400]}")
        return "\n\n".join(output)

    async def search_knowledge_graph(self, entity_name: str) -> str:
        """Get relationships and context for an entity from the knowledge graph."""
        neighbors = await self.graph_search.get_neighbors(entity_name, limit=15)
        if not neighbors:
            return f"No graph data found for entity '{entity_name}'."
        return self.graph_search.format_graph_context(neighbors)

    async def get_entity_subgraph(self, entity_name: str, depth: int = 2) -> str:
        """Get the subgraph around an entity up to N hops."""
        results = await self.graph_search.get_subgraph(entity_name, depth=depth, limit=30)
        if not results:
            return f"No subgraph data for '{entity_name}'."
        return self.graph_search.format_graph_context(results)

    async def find_connections(self, entity1: str, entity2: str) -> str:
        """Find paths and connections between two entities."""
        results = await self.graph_search.find_path(entity1, entity2, max_hops=3)
        if not results:
            return f"No connection found between '{entity1}' and '{entity2}'."
        return self.graph_search.format_graph_context(results)

    async def generate_insight(self, query: str) -> str:
        """Generate a strategic insight using hybrid retrieval + LLM synthesis."""
        # Retrieve context
        context = await self.hybrid.retrieve(query, top_k=5)

        # Generate insight
        prompt = SCENARIO_GENERATION_PROMPT.format(
            context=context["combined_context"],
            trends="(Trend data will be populated by the prediction layer)",
            relationships=context["graph_context"],
        )

        try:
            result = await self.llm.generate_json(
                prompt=prompt,
                system=SCENARIO_GENERATION_SYSTEM,
                temperature=0.3,
            )
            if isinstance(result, dict):
                return json.dumps(result, indent=2)
        except Exception as e:
            logger.error(f"Insight generation failed: {e}")

        return "Unable to generate insight at this time."

    async def get_graph_stats(self) -> str:
        """Get current knowledge graph statistics."""
        store = Neo4jStore()
        try:
            stats = await store.get_stats()
            return json.dumps(stats, indent=2)
        except Exception:
            return "Graph statistics unavailable."
