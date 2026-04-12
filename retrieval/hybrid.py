"""
Darpan — Hybrid Retrieval
Combines vector similarity search and graph traversal for Graph RAG.
"""

import logging

from llm.client import OllamaClient
from llm.prompts import QUERY_INTENT_SYSTEM, QUERY_INTENT_PROMPT
from retrieval.vector_search import VectorSearch
from retrieval.graph_search import GraphSearch

logger = logging.getLogger(__name__)


class HybridRetriever:
    """Hybrid retrieval combining semantic search and graph traversal."""

    def __init__(
        self,
        vector_search: VectorSearch | None = None,
        graph_search: GraphSearch | None = None,
        llm_client: OllamaClient | None = None,
    ):
        self.vector_search = vector_search or VectorSearch()
        self.graph_search = graph_search or GraphSearch()
        self.llm = llm_client or OllamaClient()

    async def retrieve(self, query: str, top_k: int = 10) -> dict:
        """Hybrid retrieval pipeline:
        1. Classify query intent
        2. Vector search for semantic context
        3. Extract entities → graph traversal
        4. Merge and rank results
        5. Return combined context

        Returns:
            dict with keys: vector_results, graph_results, combined_context, intent
        """
        result = {
            "query": query,
            "vector_results": [],
            "graph_results": [],
            "graph_context": "",
            "combined_context": "",
            "intent": {},
        }

        # Step 1: Classify query intent
        intent = await self._classify_intent(query)
        result["intent"] = intent

        # Step 2: Vector search (always do this)
        if intent.get("needs_semantic", True):
            vector_results = self.vector_search.search(query, top_k=top_k)
            result["vector_results"] = vector_results

        # Step 3: Graph search
        if intent.get("needs_graph", True):
            entities = intent.get("entities", [])
            
            # 🚀 Robust Fallback: if LLM extracted nothing, try regex
            if not entities:
                entities = self._extract_entities_fallback(query)
                logger.info(f"HybridRetrieval: Fallback extraction found entities: {entities}")

            graph_results = []

            for entity_name in entities:
                # Add the entity itself to ensure it's in the graph even if no neighbors
                # We try to get its full properties first
                entity_info = await self.graph_search.search_entities(entity_name, limit=1)
                if entity_info:
                    graph_results.append(entity_info[0]["props"])
                else:
                    graph_results.append({"name": entity_name, "type": "Entity"})

                neighbors = await self.graph_search.get_neighbors(entity_name, limit=10)
                graph_results.extend(neighbors)

            # If no specific entities found, try full-text search
            if not graph_results:
                search_results = await self.graph_search.search_entities(query, limit=5)
                for sr in search_results:
                    entity_name = sr.get("props", {}).get("name", "")
                    if entity_name:
                        neighbors = await self.graph_search.get_neighbors(entity_name, limit=5)
                        graph_results.extend(neighbors)

            result["graph_results"] = graph_results
            result["graph_context"] = self.graph_search.format_graph_context(graph_results)

        # Step 4: Combine contexts
        result["combined_context"] = self._merge_contexts(result)

        logger.info(
            f"HybridRetrieval: {len(result['vector_results'])} vector results, "
            f"{len(result['graph_results'])} graph results"
        )
        return result

    async def _classify_intent(self, query: str) -> dict:
        """Use LLM to classify query intent."""
        try:
            prompt = QUERY_INTENT_PROMPT.format(query=query)
            intent = await self.llm.generate_json(
                prompt=prompt,
                system=QUERY_INTENT_SYSTEM,
                temperature=0.1,
            )
            if isinstance(intent, dict):
                return intent
        except Exception as e:
            logger.warning(f"Intent classification failed: {e}")

        # Fallback: return default intent
        return {
            "intent": "analytical",
            "entities": [],
            "needs_graph": True,
            "needs_semantic": True,
            "time_sensitive": False,
            "domains": [],
        }

    @staticmethod
    def _merge_contexts(result: dict) -> str:
        """Merge vector and graph contexts into a unified context string."""
        parts = []

        # Vector search context
        if result["vector_results"]:
            parts.append("=== Relevant Documents ===")
            for doc in result["vector_results"][:5]:
                score = doc.get("score", 0)
                text = doc.get("text", "")[:700]
                metadata = doc.get("metadata", {})
                
                title = metadata.get("title", 'Untitled')
                source = metadata.get("source", 'Unknown Source')
                url = metadata.get("url", 'No URL provided')
                
                header = f"[Source: {source} | Title: {title} | URL: {url}]"
                parts.append(f"\n{header} (relevance: {score:.3f})\n{text}")

        # Graph context
        if result["graph_context"]:
            parts.append(f"\n\n=== {result['graph_context']} ===")

        return "\n".join(parts) if parts else "No relevant context found."

    def _extract_entities_fallback(self, query: str) -> list[str]:
        """Simple regex fallback for entity extraction (capitalized words)."""
        import re
        # Find capitalized words/phrases that aren't at the very start of a sentence necessarily
        # This is a 'cheap' way to find proper nouns
        words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', query)
        # Filter out some common words if necessary
        return list(set(words))
