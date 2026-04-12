import pytest
from llm.client import OllamaClient

@pytest.mark.asyncio
async def test_llm_json_parsing():
    client = OllamaClient()
    # Test JSON extraction from markdown
    raw_response = "```json\n[{\"name\": \"test\"}]\n```"
    parsed = client._parse_json(raw_response)
    assert isinstance(parsed, list)
    assert len(parsed) == 1
    assert parsed[0]["name"] == "test"
