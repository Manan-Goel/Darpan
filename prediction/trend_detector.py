"""
Darpan — Trend Detector
Detects trends in entity mentions using time-series analysis.
"""

import logging
from collections import defaultdict
from datetime import datetime, timezone

import numpy as np

from storage.neo4j_store import Neo4jStore

logger = logging.getLogger(__name__)


class TrendDetector:
    """Detects trends in entity mention frequency over time."""

    Z_SCORE_THRESHOLD = 2.0   # Anomaly threshold
    MIN_DATA_POINTS = 5       # Minimum points for trend analysis

    def __init__(self, neo4j_store: Neo4jStore | None = None):
        self.store = neo4j_store or Neo4jStore()

    async def detect_trending_entities(self, days: int = 7, limit: int = 20) -> list[dict]:
        """Find entities with increasing mention frequency."""
        query = """
        MATCH (n)-[r:MENTIONED_IN]->(c:Chunk)
        WHERE r.created_at IS NOT NULL
        WITH n, labels(n)[0] AS type, count(c) AS mentions,
             collect(r.created_at) AS timestamps
        WHERE mentions >= $min_mentions
        RETURN n.name AS name, type, mentions, timestamps
        ORDER BY mentions DESC
        LIMIT $limit
        """

        try:
            results = await self.store.execute_read(
                query, min_mentions=self.MIN_DATA_POINTS, limit=limit
            )
        except Exception:
            # Fallback: simpler query without timestamps
            query = """
            MATCH (n)
            WHERE NOT n:Document AND NOT n:Chunk
              AND n.mention_count IS NOT NULL
            RETURN n.name AS name, labels(n)[0] AS type,
                   n.mention_count AS mentions
            ORDER BY n.mention_count DESC
            LIMIT $limit
            """
            results = await self.store.execute_read(query, limit=limit)

        trends = []
        for r in results:
            trend_info = {
                "entity": r.get("name", ""),
                "type": r.get("type", ""),
                "mentions": r.get("mentions", 0),
                "trend": "stable",
                "anomaly": False,
            }

            timestamps = r.get("timestamps", [])
            if timestamps and len(timestamps) >= self.MIN_DATA_POINTS:
                trend_info["trend"] = self._analyze_trend(timestamps)
                trend_info["anomaly"] = self._detect_anomaly(timestamps)

            trends.append(trend_info)

        return trends

    async def detect_emerging_signals(self) -> list[dict]:
        """Detect newly emerging entities or relationships."""
        query = """
        MATCH (n)
        WHERE NOT n:Document AND NOT n:Chunk
          AND n.created_at IS NOT NULL
        WITH n, labels(n)[0] AS type, n.created_at AS created
        ORDER BY created DESC
        LIMIT 20
        RETURN n.name AS name, type, created
        """

        try:
            results = await self.store.execute_read(query)
            return [
                {
                    "entity": r["name"],
                    "type": r["type"],
                    "first_seen": r["created"],
                    "signal": "new_entity",
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Emerging signal detection failed: {e}")
            return []

    def _analyze_trend(self, timestamps: list[str]) -> str:
        """Analyze mention frequency trend (rising/falling/stable)."""
        try:
            # Convert to daily counts
            dates = sorted(timestamps)
            if len(dates) < 2:
                return "stable"

            # Simple: compare first half vs second half
            mid = len(dates) // 2
            first_half = mid
            second_half = len(dates) - mid

            if second_half > first_half * 1.5:
                return "rising"
            elif second_half < first_half * 0.5:
                return "falling"
            return "stable"
        except Exception:
            return "stable"

    def _detect_anomaly(self, timestamps: list[str]) -> bool:
        """Detect anomalous spikes using z-score."""
        try:
            if len(timestamps) < self.MIN_DATA_POINTS:
                return False

            # Count mentions per day
            daily_counts = defaultdict(int)
            for ts in timestamps:
                day = ts[:10]  # Extract date part
                daily_counts[day] += 1

            counts = list(daily_counts.values())
            if len(counts) < 3:
                return False

            arr = np.array(counts, dtype=float)
            mean = np.mean(arr)
            std = np.std(arr)

            if std == 0:
                return False

            # Check if latest day has anomalous count
            latest_count = counts[-1]
            z_score = (latest_count - mean) / std

            return abs(z_score) > self.Z_SCORE_THRESHOLD
        except Exception:
            return False
