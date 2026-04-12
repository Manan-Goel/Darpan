"""
Darpan — SQLite Metadata Store
Stores document metadata, ingestion logs, and deduplication tracking.
"""

import json
import logging
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from config.settings import settings

logger = logging.getLogger(__name__)


class MetadataStore:
    """SQLite-based metadata storage for documents and pipeline state."""

    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or settings.sqlite_db_path
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Initialize database schema."""
        with self._connect() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS documents (
                    doc_id TEXT PRIMARY KEY,
                    source TEXT NOT NULL,
                    url TEXT NOT NULL,
                    title TEXT,
                    domain TEXT,
                    timestamp TEXT,
                    ingested_at TEXT NOT NULL,
                    metadata TEXT,
                    processed BOOLEAN DEFAULT FALSE
                );

                CREATE TABLE IF NOT EXISTS ingestion_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    completed_at TEXT,
                    documents_count INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'running',
                    error TEXT
                );

                CREATE TABLE IF NOT EXISTS url_hashes (
                    url_hash TEXT PRIMARY KEY,
                    url TEXT NOT NULL,
                    first_seen TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_docs_domain ON documents(domain);
                CREATE INDEX IF NOT EXISTS idx_docs_source ON documents(source);
                CREATE INDEX IF NOT EXISTS idx_docs_processed ON documents(processed);
            """)
        logger.info("Metadata store initialized")

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def is_duplicate(self, doc_id: str) -> bool:
        """Check if a document has already been ingested."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM documents WHERE doc_id = ?", (doc_id,)
            ).fetchone()
            return row is not None

    def store_document(
        self, doc_id: str, source: str, url: str, title: str,
        domain: str, timestamp: datetime, metadata: dict | None = None,
    ):
        """Store document metadata."""
        with self._connect() as conn:
            conn.execute(
                """INSERT OR IGNORE INTO documents
                   (doc_id, source, url, title, domain, timestamp, ingested_at, metadata)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    doc_id, source, url, title, domain,
                    timestamp.isoformat(),
                    datetime.now(tz=timezone.utc).isoformat(),
                    json.dumps(metadata or {}),
                ),
            )

    def mark_processed(self, doc_id: str):
        """Mark a document as fully processed."""
        with self._connect() as conn:
            conn.execute(
                "UPDATE documents SET processed = TRUE WHERE doc_id = ?",
                (doc_id,),
            )

    def log_ingestion_start(self, source: str) -> int:
        """Log the start of an ingestion run. Returns the log ID."""
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO ingestion_log (source, started_at) VALUES (?, ?)",
                (source, datetime.now(tz=timezone.utc).isoformat()),
            )
            return cursor.lastrowid

    def log_ingestion_end(self, log_id: int, count: int, status: str = "completed", error: str = ""):
        """Log the end of an ingestion run."""
        with self._connect() as conn:
            conn.execute(
                """UPDATE ingestion_log
                   SET completed_at = ?, documents_count = ?, status = ?, error = ?
                   WHERE id = ?""",
                (datetime.now(tz=timezone.utc).isoformat(), count, status, error, log_id),
            )

    def get_recent_documents(self, limit: int = 50) -> list[dict]:
        """Get recently ingested documents."""
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT doc_id, source, title, domain, timestamp, ingested_at, processed
                   FROM documents ORDER BY ingested_at DESC LIMIT ?""",
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_stats(self) -> dict:
        """Get metadata store statistics."""
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
            processed = conn.execute("SELECT COUNT(*) FROM documents WHERE processed = TRUE").fetchone()[0]
            domains = conn.execute(
                "SELECT domain, COUNT(*) as cnt FROM documents GROUP BY domain"
            ).fetchall()
            return {
                "total_documents": total,
                "processed_documents": processed,
                "unprocessed_documents": total - processed,
                "by_domain": {r["domain"]: r["cnt"] for r in domains},
            }
