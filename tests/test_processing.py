import pytest
from processing.cleaner import TextCleaner
from processing.chunker import TextChunker
from ingestion.base import RawDocument
from datetime import datetime, timezone

def test_cleaner():
    cleaner = TextCleaner()
    raw = "<p>Test <b>HTML</b></p>   \n\n  Text."
    cleaned = cleaner.clean(raw)
    assert "Test HTML Text." in cleaned or "Test HTML" in cleaned

def test_chunker():
    chunker = TextChunker(chunk_size=50, chunk_overlap=10)
    text = "This is a long sentence that should be split into multiple chunks if it exceeds the chunk length."
    chunks = chunker.chunk(text, doc_id="1", metadata={})
    assert len(chunks) > 0
    assert chunks[0].doc_id == "1"
