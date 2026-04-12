"""
Darpan — Metadata Tagger
Auto-tags documents with domain, region, and other metadata using keyword heuristics.
"""

import re
import logging
from datetime import datetime, timezone

from ingestion.base import RawDocument

logger = logging.getLogger(__name__)


# Domain classification keywords
DOMAIN_KEYWORDS: dict[str, list[str]] = {
    "geopolitics": [
        "diplomat", "embassy", "sanction", "treaty", "alliance", "sovereignty",
        "territory", "border", "conflict", "war", "peace", "negotiation",
        "un ", "united nations", "nato", "foreign policy", "geopolit",
        "annexation", "coup", "election", "government", "regime",
    ],
    "economics": [
        "gdp", "inflation", "trade", "tariff", "export", "import", "currency",
        "stock market", "recession", "debt", "fiscal", "monetary", "central bank",
        "interest rate", "employment", "unemployment", "investment", "economic",
        "supply chain", "commodity", "oil price", "imf", "world bank",
    ],
    "defense": [
        "military", "army", "navy", "air force", "missile", "nuclear",
        "weapon", "defense", "defence", "security", "intelligence", "espionage",
        "cyber attack", "drone", "ammunition", "troops", "deployment",
        "pentagon", "warfare", "arms deal", "deterrence",
    ],
    "technology": [
        "artificial intelligence", " ai ", "machine learning", "quantum",
        "semiconductor", "chip", "software", "cyber", "tech company",
        "innovation", "startup", "blockchain", "5g", "6g", "space",
        "satellite", "robotics", "autonomous", "biotech", "nanotech",
    ],
    "climate": [
        "climate change", "global warming", "emission", "carbon",
        "renewable", "solar", "wind energy", "pollution", "deforestation",
        "biodiversity", "sea level", "drought", "flood", "wildfire",
        "paris agreement", "cop2", "sustainability", "green energy",
        "fossil fuel", "methane", "ozone",
    ],
    "society": [
        "human rights", "refugee", "migration", "protest", "inequality",
        "education", "health", "pandemic", "vaccine", "poverty",
        "population", "democracy", "freedom", "censorship", "media",
        "social", "cultural", "religion", "ethnic",
    ],
}

# Region detection patterns
REGION_PATTERNS: dict[str, list[str]] = {
    "north_america": ["united states", "usa", "canada", "mexico", "american"],
    "south_america": ["brazil", "argentina", "colombia", "chile", "venezuela", "peru", "latin america"],
    "europe": ["european union", "eu ", "germany", "france", "uk ", "britain", "spain", "italy", "nato"],
    "middle_east": ["iran", "iraq", "syria", "israel", "saudi", "yemen", "qatar", "uae", "middle east"],
    "east_asia": ["china", "japan", "south korea", "north korea", "taiwan", "beijing", "tokyo"],
    "south_asia": ["india", "pakistan", "bangladesh", "sri lanka", "nepal", "afghanistan"],
    "southeast_asia": ["asean", "indonesia", "vietnam", "philippines", "thailand", "myanmar", "singapore"],
    "africa": ["africa", "nigeria", "south africa", "kenya", "ethiopia", "egypt", "congo"],
    "central_asia": ["kazakhstan", "uzbekistan", "turkmenistan", "kyrgyzstan", "tajikistan"],
    "oceania": ["australia", "new zealand", "pacific island"],
}


class MetadataTagger:
    """Tags documents with domain, region, and enriched metadata."""

    def tag(self, doc: RawDocument) -> RawDocument:
        """Enrich a RawDocument with classification metadata."""
        text_lower = f"{doc.title} {doc.content}".lower()

        # Domain classification
        if doc.domain == "unknown":
            doc.domain = self._classify_domain(text_lower)

        # Region detection
        regions = self._detect_regions(text_lower)
        doc.metadata["regions"] = regions

        # Sentiment hint (simple keyword-based)
        doc.metadata["sentiment_hint"] = self._detect_sentiment(text_lower)

        # Urgency indicator
        doc.metadata["urgency"] = self._detect_urgency(text_lower)

        # Ensure timestamp
        if doc.timestamp is None:
            doc.timestamp = datetime.now(tz=timezone.utc)

        return doc

    def _classify_domain(self, text: str) -> str:
        """Classify document into a domain based on keyword frequency."""
        scores: dict[str, int] = {}
        for domain, keywords in DOMAIN_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text)
            if score > 0:
                scores[domain] = score

        if not scores:
            return "unknown"
        return max(scores, key=scores.get)  # type: ignore

    def _detect_regions(self, text: str) -> list[str]:
        """Detect geographical regions mentioned in text."""
        regions = []
        for region, patterns in REGION_PATTERNS.items():
            if any(p in text for p in patterns):
                regions.append(region)
        return regions

    @staticmethod
    def _detect_sentiment(text: str) -> str:
        """Simple positive/negative/neutral sentiment hint."""
        positive = ["agreement", "growth", "peace", "cooperation", "progress", "success", "improvement"]
        negative = ["conflict", "crisis", "war", "attack", "threat", "decline", "failure", "collapse"]

        pos_count = sum(1 for w in positive if w in text)
        neg_count = sum(1 for w in negative if w in text)

        if pos_count > neg_count + 2:
            return "positive"
        elif neg_count > pos_count + 2:
            return "negative"
        return "neutral"

    @staticmethod
    def _detect_urgency(text: str) -> str:
        """Detect urgency level from text keywords."""
        high_urgency = ["breaking", "urgent", "emergency", "crisis", "imminent", "escalat"]
        medium_urgency = ["developing", "concern", "warning", "alert", "significant"]

        if any(w in text for w in high_urgency):
            return "high"
        elif any(w in text for w in medium_urgency):
            return "medium"
        return "low"
