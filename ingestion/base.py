"""
Darpan — Base Ingestion Interface
All ingestors implement this abstract class.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class RawDocument:
    """Represents a single ingested document before processing."""
    source: str                          # e.g., "rss:bbc", "api:worldbank", "file:pdf"
    url: str                             # Source URL or file path
    title: str                           # Document title
    content: str                         # Raw text content
    timestamp: datetime                  # Publication or ingestion time
    domain: str = "unknown"              # geopolitics, economics, defense, etc.
    metadata: dict = field(default_factory=dict)  # Extra metadata
    doc_id: Optional[str] = None         # Unique ID (SHA256 of URL)

    def __post_init__(self):
        import hashlib
        if self.doc_id is None:
            self.doc_id = hashlib.sha256(self.url.encode()).hexdigest()[:16]


class BaseIngestor(ABC):
    """Abstract base class for all ingestion pipelines."""

    @abstractmethod
    async def ingest(self) -> list[RawDocument]:
        """Ingest data and return a list of RawDocuments."""
        ...

    @abstractmethod
    def source_name(self) -> str:
        """Return a human-readable name for this source."""
        ...
