"""
Darpan — Text Chunker
Splits documents into overlapping chunks for LLM processing.
"""

import logging
from dataclasses import dataclass, field
from typing import Optional

from config.settings import settings

logger = logging.getLogger(__name__)


@dataclass
class Chunk:
    """A text chunk with metadata linking back to its parent document."""
    chunk_id: str
    text: str
    doc_id: str
    chunk_index: int
    total_chunks: int
    metadata: dict = field(default_factory=dict)


class TextChunker:
    """Recursive text splitter that preserves sentence boundaries."""

    def __init__(
        self,
        chunk_size: int | None = None,
        chunk_overlap: int | None = None,
    ):
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap

    def chunk(self, text: str, doc_id: str, metadata: dict | None = None) -> list[Chunk]:
        """Split text into overlapping chunks."""
        if not text.strip():
            return []

        sentences = self._split_into_sentences(text)
        chunks = self._merge_sentences(sentences)

        result = []
        for i, chunk_text in enumerate(chunks):
            chunk = Chunk(
                chunk_id=f"{doc_id}_chunk_{i}",
                text=chunk_text.strip(),
                doc_id=doc_id,
                chunk_index=i,
                total_chunks=len(chunks),
                metadata=metadata or {},
            )
            result.append(chunk)

        return result

    def _split_into_sentences(self, text: str) -> list[str]:
        """Split text into sentences using heuristic rules."""
        import re
        # Split on sentence boundaries (.!?) followed by space and capital letter
        # This handles abbreviations better than simple splits
        sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
        # Further split very long "sentences" (likely paragraphs without proper punctuation)
        result = []
        for sent in sentences:
            if len(sent) > self.chunk_size:
                # Split on newlines or double spaces
                sub_parts = re.split(r'\n+|\s{2,}', sent)
                result.extend(sub_parts)
            else:
                result.append(sent)
        return [s.strip() for s in result if s.strip()]

    def _merge_sentences(self, sentences: list[str]) -> list[str]:
        """Merge sentences into chunks respecting size limits with overlap."""
        if not sentences:
            return []

        chunks = []
        current_chunk: list[str] = []
        current_length = 0

        for sentence in sentences:
            sentence_length = len(sentence)

            # If a single sentence exceeds chunk_size, force-split it
            if sentence_length > self.chunk_size:
                # Flush current chunk
                if current_chunk:
                    chunks.append(" ".join(current_chunk))
                    current_chunk = []
                    current_length = 0

                # Split the long sentence by character count
                for start in range(0, sentence_length, self.chunk_size - self.chunk_overlap):
                    chunks.append(sentence[start:start + self.chunk_size])
                continue

            if current_length + sentence_length + 1 > self.chunk_size:
                # Finalize current chunk
                chunks.append(" ".join(current_chunk))

                # Overlap: carry forward some sentences
                overlap_text = " ".join(current_chunk)
                overlap_sentences = []
                overlap_length = 0
                for s in reversed(current_chunk):
                    if overlap_length + len(s) < self.chunk_overlap:
                        overlap_sentences.insert(0, s)
                        overlap_length += len(s) + 1
                    else:
                        break

                current_chunk = overlap_sentences
                current_length = sum(len(s) for s in current_chunk) + max(0, len(current_chunk) - 1)

            current_chunk.append(sentence)
            current_length += sentence_length + 1

        # Don't forget the last chunk
        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks
