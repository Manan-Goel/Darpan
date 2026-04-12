"""
Darpan — FAISS Vector Store
Manages FAISS index for semantic search with metadata storage.
"""

import json
import logging
from pathlib import Path
from dataclasses import dataclass, field

import numpy as np

from config.settings import settings

logger = logging.getLogger(__name__)


@dataclass
class VectorDocument:
    """A document stored in the vector database."""
    doc_id: str
    chunk_id: str
    text: str
    embedding: list[float]
    metadata: dict = field(default_factory=dict)


class VectorStore:
    """FAISS-based vector store with metadata sidecar."""

    def __init__(self, index_path: str | None = None, dimension: int | None = None):
        self.index_path = Path(index_path or settings.faiss_index_path)
        self.dimension = dimension or settings.embedding_dimension
        self._index = None
        self._documents: list[dict] = []  # Metadata sidecar
        self._metadata_path = self.index_path.with_suffix(".meta.json")

    def _ensure_index(self):
        """Lazy-load or create FAISS index."""
        if self._index is None:
            import faiss
            if self.index_path.exists():
                self._index = faiss.read_index(str(self.index_path))
                self._load_metadata()
                logger.info(f"Loaded FAISS index: {self._index.ntotal} vectors")
            else:
                self._index = faiss.IndexFlatIP(self.dimension)  # Inner product (cosine with normalized vectors)
                self._documents = []
                logger.info(f"Created new FAISS index (dim={self.dimension})")

    def add(self, documents: list[VectorDocument]):
        """Add documents to the vector store."""
        self._ensure_index()

        if not documents:
            return

        embeddings = np.array(
            [doc.embedding for doc in documents], dtype=np.float32
        )
        # Normalize for cosine similarity
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        norms[norms == 0] = 1
        embeddings = embeddings / norms

        self._index.add(embeddings)

        for doc in documents:
            self._documents.append({
                "doc_id": doc.doc_id,
                "chunk_id": doc.chunk_id,
                "text": doc.text,
                "metadata": doc.metadata,
            })

        logger.info(f"Added {len(documents)} vectors (total: {self._index.ntotal})")

    def search(self, query_embedding: list[float], top_k: int = 10) -> list[dict]:
        """Search for similar documents."""
        self._ensure_index()

        if self._index.ntotal == 0:
            return []

        query = np.array([query_embedding], dtype=np.float32)
        # Normalize query
        norm = np.linalg.norm(query)
        if norm > 0:
            query = query / norm

        k = min(top_k, self._index.ntotal)
        scores, indices = self._index.search(query, k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self._documents):
                continue
            doc = self._documents[idx].copy()
            doc["score"] = float(score)
            results.append(doc)

        return results

    def save(self):
        """Persist index and metadata to disk."""
        self._ensure_index()
        self.index_path.parent.mkdir(parents=True, exist_ok=True)

        import faiss
        faiss.write_index(self._index, str(self.index_path))
        self._save_metadata()
        logger.info(f"Saved FAISS index ({self._index.ntotal} vectors) to {self.index_path}")

    def _load_metadata(self):
        """Load metadata sidecar file."""
        if self._metadata_path.exists():
            with open(self._metadata_path, "r", encoding="utf-8") as f:
                self._documents = json.load(f)

    def _save_metadata(self):
        """Save metadata sidecar file."""
        with open(self._metadata_path, "w", encoding="utf-8") as f:
            json.dump(self._documents, f, ensure_ascii=False)

    @property
    def count(self) -> int:
        """Return the number of vectors in the index."""
        self._ensure_index()
        return self._index.ntotal
