"""
Darpan — Scenario Generator
Uses LLM to generate strategic scenarios based on graph + trend signals.
"""

import json
import logging

from llm.client import OllamaClient
from llm.prompts import SCENARIO_GENERATION_SYSTEM, SCENARIO_GENERATION_PROMPT
from prediction.trend_detector import TrendDetector
from prediction.graph_signals import GraphSignalAnalyzer
from retrieval.hybrid import HybridRetriever

logger = logging.getLogger(__name__)


class ScenarioGenerator:
    """Generates strategic insights and scenarios using LLM + data signals."""

    def __init__(
        self,
        llm_client: OllamaClient | None = None,
        trend_detector: TrendDetector | None = None,
        graph_analyzer: GraphSignalAnalyzer | None = None,
        hybrid_retriever: HybridRetriever | None = None,
    ):
        self.llm = llm_client or OllamaClient()
        self.trends = trend_detector or TrendDetector()
        self.graph_signals = graph_analyzer or GraphSignalAnalyzer()
        self.hybrid = hybrid_retriever or HybridRetriever()

    async def generate_insight(self, topic: str) -> dict:
        """Generate a comprehensive insight on a topic.

        Returns dict with: insight_summary, key_factors, scenarios,
                          suggested_actions, confidence, data_gaps
        """
        # Gather signals
        trend_data = await self.trends.detect_trending_entities(limit=10)
        crisis_indicators = await self.graph_signals.get_crisis_indicators()
        retrieval = await self.hybrid.retrieve(topic, top_k=5)

        # Format inputs for the prompt
        trends_text = json.dumps(trend_data[:5], indent=2, default=str)
        relationships_text = retrieval.get("graph_context", "No graph data available.")
        context_text = retrieval.get("combined_context", "No context available.")

        prompt = SCENARIO_GENERATION_PROMPT.format(
            context=context_text,
            trends=trends_text,
            relationships=relationships_text,
        )

        try:
            result = await self.llm.generate_json(
                prompt=prompt,
                system=SCENARIO_GENERATION_SYSTEM,
                temperature=0.3,
            )

            if isinstance(result, dict):
                # Add crisis indicators
                result["crisis_indicators"] = crisis_indicators
                return result

        except Exception as e:
            logger.error(f"Scenario generation failed: {e}")

        # Fallback response
        return {
            "insight_summary": f"Analysis of '{topic}' is limited due to insufficient data.",
            "key_factors": [],
            "scenarios": [],
            "suggested_actions": ["Ingest more data sources related to this topic"],
            "confidence": {"level": "low", "reasoning": "Insufficient data for analysis"},
            "data_gaps": ["More data needed on this topic"],
            "crisis_indicators": crisis_indicators,
        }

    async def generate_daily_briefing(self) -> dict:
        """Generate an automated daily intelligence briefing."""
        trends = await self.trends.detect_trending_entities(limit=10)
        signals = await self.graph_signals.get_crisis_indicators()
        emerging = await self.graph_signals.detect_emerging_relationships()

        briefing_prompt = f"""Generate a daily intelligence briefing based on the following data.

Trending Entities: {json.dumps(trends[:5], default=str)}
Crisis Indicators: {json.dumps(signals, default=str)}
Emerging Relationships: {json.dumps(emerging[:5], default=str)}

Format your response as a JSON object with:
- "headline": A one-line headline for today's briefing
- "key_developments": Array of 3-5 key development summaries
- "watch_list": Array of entities/situations to monitor
- "risk_assessment": Overall risk level (low/medium/high) with reasoning

Return ONLY JSON."""

        try:
            result = await self.llm.generate_json(
                prompt=briefing_prompt,
                system=SCENARIO_GENERATION_SYSTEM,
                temperature=0.3,
            )
            if isinstance(result, dict):
                return result
        except Exception as e:
            logger.error(f"Daily briefing generation failed: {e}")

        return {
            "headline": "Daily briefing unavailable",
            "key_developments": [],
            "watch_list": [],
            "risk_assessment": "Data insufficient for assessment",
        }
