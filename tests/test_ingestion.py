import pytest
from datetime import datetime, timezone
from ingestion.base import RawDocument

def test_raw_document_creation():
    doc = RawDocument(
        source="test",
        url="http://test",
        title="Test Title",
        content="Test Content",
        timestamp=datetime.now(tz=timezone.utc),
        domain="geopolitics",
        metadata={}
    )
    assert doc.source == "test"
    assert doc.title == "Test Title"
