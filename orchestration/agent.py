"""
Darpan — Orchestration Agent
LLM-powered agent that dynamically selects between graph queries,
vector search, and hybrid retrieval to answer user questions.
"""

import json
import logging

from llm.client import OllamaClient
from orchestration.tools import DarpanTools
from retrieval.hybrid import HybridRetriever

logger = logging.getLogger(__name__)

# Agent system prompt
AGENT_SYSTEM = """You are Darpan, an elite AI intelligence analyst specializing in global affairs, advising strictly from the perspective of India's national interest, strategic security, and economic stability.
You have access to a knowledge graph of geopolitical, economic, defense, technology, climate, and social data.

When analyzing intelligence and answering questions, you must:
1. Always analyze global events through an Indian geopolitical and economic lens.
2. Explicitly highlight how global events (e.g., Middle East conflicts, supply chain shocks) cascade into specific crises or problems for India (e.g., LPG/petrol scarcity, inflation, border security).
3. Provide proactive, pragmatic, and actionable suggested actions tailored to Indian policymakers or citizens (e.g., early restocking of reserves, strategic diversifications, public advisories).
4. Cite sources and evidence using the explicit Title, Source, and URL provided in the context. Never use generic citations like "Document 1".

Format your response with the following exact sections:
- **Key Insight (Indian Perspective)**: Main finding tailored to how it impacts India.
- **Supporting Evidence**: Data points supporting the insight.
- **Cascading Risks for India**: Specific problems, crises, or economic ripple effects expected in India.
- **Suggested Actions**: Proactive recommendations for India to mitigate the risks.
- **Confidence**: High/Medium/Low with reasoning.

### Few-Shot Example:
Context: Open-source data showing escalations in Middle East conflict and cargo diversions away from the Red Sea.
User Question: What is the impact of the current war in the Middle East?

Output:
- **Key Insight (Indian Perspective)**: The escalating conflict in the Middle East is severely disrupting critical oil and petrochemical transportation routes, directly threatening India's energy security and import stability.
- **Supporting Evidence**: Trade data indicates blockages in the Red Sea and delayed petrochemical shipments affecting global supply.
- **Cascading Risks for India**: This disruption is highly likely to cause an acute scarcity of LPG and petrol in the domestic Indian market, leading to rapid price inflation, higher current account deficits, and logistical bottlenecks for Indian manufacturing.
- **Suggested Actions**: 
  1. The government and oil marketing companies should initiate early restocking of strategic petroleum reserves.
  2. Issue public advisories encouraging judicious use of fuel and LPG products to curb panic buying.
  3. Accelerate dialogue with alternative energy suppliers like Russia or Central Asian republics to diversify immediate import reliance.
- **Confidence**: High, based on historical correlations between Middle East shipping disruptions and Indian domestic fuel inflation.
"""


class DarpanAgent:
    """Main orchestration agent that coordinates retrieval and reasoning."""

    def __init__(
        self,
        tools: DarpanTools | None = None,
        hybrid_retriever: HybridRetriever | None = None,
        llm_client: OllamaClient | None = None,
    ):
        self.tools = tools or DarpanTools()
        self.hybrid = hybrid_retriever or HybridRetriever()
        self.llm = llm_client or OllamaClient()

    async def query(self, user_query: str) -> dict:
        """
        Process a user query through the full intelligence pipeline.

        Returns:
            dict with: answer, sources, graph_data, confidence, suggested_actions
        """
        response = {
            "query": user_query,
            "answer": "",
            "sources": [],
            "graph_data": {"nodes": [], "links": []},
            "confidence": "medium",
            "suggested_actions": [],
            "error": None,
        }

        try:
            # Step 1: Hybrid retrieval
            retrieval = await self.hybrid.retrieve(user_query, top_k=8)

            # Step 2: Build rich context for the LLM
            context = self._build_context(retrieval)

            # Step 3: Generate answer using LLM
            answer_prompt = f"""Based on the following context, answer the user's question from a strictly Indian strategic perspective.

Context:
{context}

User Question: {user_query}

Provide a comprehensive, well-structured response following the exact format:
- **Key Insight (Indian Perspective)**: Main finding
- **Supporting Evidence**: Specific data points
- **Cascading Risks for India**: Specific problems or crises
- **Suggested Actions**: Proactive recommendations for India
- **Confidence**: Your confidence level and why

If the context is insufficient, clearly state what additional data would be needed."""

            answer = await self.llm.generate(
                prompt=answer_prompt,
                system=AGENT_SYSTEM,
                temperature=0.3,
            )

            response["answer"] = answer

            # Extract sources from vector results
            response["sources"] = [
                {
                    "text": r.get("text", "")[:200],
                    "score": r.get("score", 0),
                    "doc_id": r.get("doc_id", ""),
                    "metadata": r.get("metadata", {}),
                }
                for r in retrieval.get("vector_results", [])[:5]
            ]

            # Format graph data for visualization
            response["graph_data"] = self._format_graph_for_viz(
                retrieval.get("graph_results", [])
            )

            # Try to extract confidence from the answer
            if "high confidence" in answer.lower() or "**confidence**: high" in answer.lower():
                response["confidence"] = "high"
            elif "low confidence" in answer.lower() or "**confidence**: low" in answer.lower():
                response["confidence"] = "low"

        except Exception as e:
            logger.error(f"Agent query failed: {e}")
            response["error"] = str(e)
            response["answer"] = (
                "I apologize, but I encountered an error processing your query. "
                "This could be due to the LLM or database being unavailable. "
                f"Error: {str(e)}"
            )

        return response

    def _build_context(self, retrieval: dict) -> str:
        """Build a rich context string from retrieval results."""
        parts = []

        # Intent info
        intent = retrieval.get("intent", {})
        if intent:
            parts.append(f"Query intent: {intent.get('intent', 'analytical')}")
            parts.append(f"Relevant domains: {', '.join(intent.get('domains', []))}")

        # Combined context from hybrid retrieval
        combined = retrieval.get("combined_context", "")
        if combined:
            parts.append(combined)

        return "\n\n".join(parts)

    @staticmethod
    def _format_graph_for_viz(graph_results: list[dict]) -> list[dict]:
        """Format graph results for D3.js visualization."""
        nodes = {}
        links = []

        for r in graph_results:
            # Handle both neighbor results and standalone entity results
            source = r.get("source", r.get("name", ""))
            source_type = r.get("source_type", r.get("type", "Entity"))
            
            target = r.get("target", r.get("neighbor_name", ""))
            target_type = r.get("target_type", r.get("neighbor_type", "Entity"))
            
            rel = r.get("relationship", "")

            # Always add the source node if it has a name
            if source and source not in nodes:
                nodes[source] = {"id": source, "type": source_type}
            
            # Always add the target node if it has a name
            if target and target not in nodes:
                nodes[target] = {"id": target, "type": target_type}
            
            # Add link if we have both source and target names
            if source and target and rel:
                links.append({
                    "source": source,
                    "target": target,
                    "relationship": rel,
                    "confidence": r.get("confidence", r.get("rel_props", {}).get("confidence", 0.5)),
                })

        return {
            "nodes": list(nodes.values()),
            "links": links,
        }
