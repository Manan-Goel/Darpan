"""
Darpan — Summarizer
Generates summaries and embeddings for the vector store.
"""

import logging
from dataclasses import dataclass

from llm.client import OllamaClient
from llm.prompts import SUMMARIZATION_SYSTEM, SUMMARIZATION_PROMPT
from config.settings import settings

logger = logging.getLogger(__name__)


@dataclass
class Summary:
    text: str
    key_actors: list[str]
    domain: str
    sentiment: str
    significance: str


class Summarizer:
    """Generates structured summaries using the LLM."""

    def __init__(self, llm_client: OllamaClient | None = None):
        self.llm = llm_client or OllamaClient()

    async def summarize(self, text: str) -> Summary:
        """Generate a structured summary of the text."""
        prompt = SUMMARIZATION_PROMPT.format(text=text[:3000])

        try:
            raw = await self.llm.generate_json(
                prompt=prompt,
                system=SUMMARIZATION_SYSTEM,
                temperature=0.2,
            )

            if isinstance(raw, dict):
                return Summary(
                    text=raw.get("summary", text[:200]),
                    key_actors=raw.get("key_actors", []),
                    domain=raw.get("domain", "unknown"),
                    sentiment=raw.get("sentiment", "neutral"),
                    significance=raw.get("significance", "medium"),
                )
        except Exception as e:
            logger.error(f"Summarization failed: {e}")

        # Fallback: return first 200 chars as summary
        return Summary(
            text=text[:200] + "...",
            key_actors=[],
            domain="unknown",
            sentiment="neutral",
            significance="medium",
        )


class EmbeddingGenerator:
    """Generates embeddings using sentence-transformers."""

    def __init__(self):
        self._model = None

    def _load_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(settings.embedding_model)
            logger.info(f"Loaded embedding model: {settings.embedding_model}")

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a list of texts."""
        self._load_model()
        embeddings = self._model.encode(texts, show_progress_bar=False)
        return embeddings.tolist()

    def embed_single(self, text: str) -> list[float]:
        """Generate embedding for a single text."""
        return self.embed([text])[0]
