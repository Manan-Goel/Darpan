"""
Darpan — Document Ingestor
Processes local PDF and text files from a watched directory.
"""

import logging
from datetime import datetime, timezone
from pathlib import Path

from ingestion.base import BaseIngestor, RawDocument
from config.settings import settings
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import asyncio

logger = logging.getLogger(__name__)


class DocumentIngestor(BaseIngestor):
    """Ingests documents (PDF, TXT, MD) from a local directory."""

    SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}

    def __init__(self, directory: str | None = None):
        self.directory = Path(directory or settings.document_input_dir)

    def source_name(self) -> str:
        return "file:document"

    async def ingest(self) -> list[RawDocument]:
        if not self.directory.exists():
            self.directory.mkdir(parents=True, exist_ok=True)
            logger.info(f"DocumentIngestor: Created directory {self.directory}")
            return []

        documents = []
        for filepath in self.directory.rglob("*"):
            if filepath.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
                continue
            if filepath.is_file():
                try:
                    doc = self._process_file(filepath)
                    if doc:
                        documents.append(doc)
                except Exception as e:
                    logger.error(f"DocumentIngestor: Error processing {filepath}: {e}")

        logger.info(f"DocumentIngestor: Ingested {len(documents)} documents")
        return documents

    def _process_file(self, filepath: Path) -> RawDocument | None:
        """Process a single file into a RawDocument."""
        if filepath.suffix.lower() == ".pdf":
            content = self._extract_pdf(filepath)
        else:
            content = filepath.read_text(encoding="utf-8", errors="ignore")

        if not content or len(content.strip()) < 50:
            logger.warning(f"DocumentIngestor: Skipping {filepath.name} (too short)")
            return None

        return RawDocument(
            source=f"file:{filepath.suffix.lstrip('.')}",
            url=str(filepath.resolve()),
            title=filepath.stem.replace("_", " ").replace("-", " ").title(),
            content=content,
            timestamp=datetime.fromtimestamp(
                filepath.stat().st_mtime, tz=timezone.utc
            ),
            domain="unknown",  # Will be classified by tagger
            metadata={
                "filename": filepath.name,
                "file_size": filepath.stat().st_size,
                "file_type": filepath.suffix.lower(),
            },
        )

    @staticmethod
    def _extract_pdf(filepath: Path) -> str:
        """Extract text from a PDF file using PyMuPDF."""
        try:
            import fitz  # PyMuPDF

            doc = fitz.open(str(filepath))
            text_parts = []
            for page in doc:
                text_parts.append(page.get_text())
            doc.close()
            return "\n".join(text_parts)
        except ImportError:
            logger.error("PyMuPDF not installed. Install with: pip install PyMuPDF")
            return ""
        except Exception as e:
            logger.error(f"PDF extraction failed for {filepath}: {e}")
            return ""


class DocumentHandler(FileSystemEventHandler):
    """Handles file system events for new documents."""
    def __init__(self, ingestor: DocumentIngestor, loop: asyncio.AbstractEventLoop | None = None):
        self.ingestor = ingestor
        self.loop = loop

    def on_created(self, event):
        if not event.is_directory:
            filepath = Path(event.src_path)
            if filepath.suffix.lower() in self.ingestor.SUPPORTED_EXTENSIONS:
                logger.info(f"DocumentWatcher: New file detected {filepath.name}")
                if self.loop and self.loop.is_running():
                    # Thread-safe scheduling from watchdog's background thread
                    asyncio.run_coroutine_threadsafe(self._process_single_file(filepath), self.loop)
                else:
                    # Fallback if running outside of FastAPI / main loop
                    try:
                        asyncio.run(self._process_single_file(filepath))
                    except Exception as e:
                        logger.error(f"DocumentWatcher fallback failed: {e}")

    async def _process_single_file(self, filepath: Path):
        """Run the ingestion pipeline for a single new file."""
        doc = self.ingestor._process_file(filepath)
        if doc:
            try:
                from scripts.run_pipeline import (
                    run_processing, run_metadata_storage, 
                    run_vector_indexing, run_extraction, run_graph_building
                )
                chunks = await run_processing([doc])
                await run_metadata_storage([doc])
                await run_vector_indexing(chunks)
                results = await run_extraction(chunks)
                if results:
                    await run_graph_building(results)
                logger.info(f"DocumentWatcher: Successfully ingested {filepath.name}")
            except Exception as e:
                logger.error(f"DocumentWatcher: Pipeline failed for {filepath.name}: {e}")


class DocumentWatcher:
    """Watches the document directory for new files in real-time."""
    def __init__(self, directory: str | None = None, loop: asyncio.AbstractEventLoop | None = None):
        self.directory = Path(directory or settings.document_input_dir)
        self.ingestor = DocumentIngestor(str(self.directory))
        self.observer = Observer()
        self.handler = DocumentHandler(self.ingestor, loop)

    def start(self):
        if not self.directory.exists():
            self.directory.mkdir(parents=True, exist_ok=True)
        self.observer.schedule(self.handler, str(self.directory), recursive=True)
        self.observer.start()
        logger.info(f"DocumentWatcher: Started watching {self.directory}")

    def stop(self):
        self.observer.stop()
        self.observer.join()
