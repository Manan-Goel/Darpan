"""
Darpan — Vector Similarity Search
Semantic search using FAISS embeddings.
"""

import logging

from llm.summarizer import EmbeddingGenerator
from storage.vector_store import VectorStore

logger = logging.getLogger(__name__)


class VectorSearch:
    """Semantic search over the FAISS vector store."""

    def __init__(
        self,
        vector_store: VectorStore | None = None,
        embedder: EmbeddingGenerator | None = None,
    ):
        self.store = vector_store or VectorStore()
        self.embedder = embedder or EmbeddingGenerator()

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        """Search for documents semantically similar to the query.

        Returns list of dicts with: text, doc_id, chunk_id, score, metadata.
        """
        # Generate query embedding
        query_embedding = self.embedder.embed_single(query)

        # Search FAISS
        results = self.store.search(query_embedding, top_k=top_k)

        logger.info(f"VectorSearch: Found {len(results)} results for: '{query[:50]}...'")
        return results
