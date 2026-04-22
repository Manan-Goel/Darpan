"""
Darpan — Central Configuration
Uses pydantic-settings for type-safe environment variable loading.
"""

from enum import Enum
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Domain(str, Enum):
    GEOPOLITICS = "geopolitics"
    ECONOMICS = "economics"
    DEFENSE = "defense"
    TECHNOLOGY = "technology"
    CLIMATE = "climate"
    SOCIETY = "society"
    UNKNOWN = "unknown"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── Neo4j ──────────────────────────────────────────────
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "darpan_password"

    # ── Ollama ─────────────────────────────────────────────
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:latest"

    # ── Embeddings ─────────────────────────────────────────
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_dimension: int = 384  # MiniLM output dim

    # ── FAISS ──────────────────────────────────────────────
    faiss_index_path: str = "./data/faiss_index"

    # ── SQLite ─────────────────────────────────────────────
    sqlite_db_path: str = "./data/metadata.db"

    # ── Ingestion ──────────────────────────────────────────
    document_input_dir: str = "./data/documents"
    ingestion_interval_minutes: int = 30

    # ── Chunking ───────────────────────────────────────────
    chunk_size: int = 800
    chunk_overlap: int = 100

    # ── Server ─────────────────────────────────────────────
    host: str = "0.0.0.0"
    port: int = 7860

    # ── RSS Feeds ──────────────────────────────────────────
    rss_feeds: list[dict] = [
        {"url": "https://feeds.bbci.co.uk/news/world/rss.xml", "domain": "geopolitics"},
        {"url": "https://rss.nytimes.com/services/xml/rss/nyt/World.xml", "domain": "geopolitics"},
        {"url": "https://feeds.reuters.com/reuters/worldNews", "domain": "geopolitics"},
        {"url": "https://feeds.bbci.co.uk/news/technology/rss.xml", "domain": "technology"},
        {"url": "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml", "domain": "climate"},
        {"url": "https://feeds.bbci.co.uk/news/business/rss.xml", "domain": "economics"},
    ]

    def ensure_directories(self) -> None:
        """Create required data directories if they don't exist."""
        Path(self.faiss_index_path).parent.mkdir(parents=True, exist_ok=True)
        Path(self.sqlite_db_path).parent.mkdir(parents=True, exist_ok=True)
        Path(self.document_input_dir).mkdir(parents=True, exist_ok=True)


settings = Settings()
