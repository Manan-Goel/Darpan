"""
Darpan — Ollama LLM Client
Async wrapper for the Ollama local LLM with structured JSON output parsing.
"""

import json
import logging
from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import settings

logger = logging.getLogger(__name__)


class OllamaClient:
    """Async client for Ollama LLM API."""

    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
    ):
        self.base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self.model = model or settings.ollama_model

    async def is_available(self) -> bool:
        """Check if Ollama server is running and model is available."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                if response.status_code == 200:
                    models = [m["name"] for m in response.json().get("models", [])]
                    # Check if model name matches (with or without :latest tag)
                    return any(
                        self.model in m or m.startswith(self.model)
                        for m in models
                    )
            return False
        except Exception:
            return False

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def generate(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.1,
        max_tokens: int = 4096,
    ) -> str:
        """Generate text from the LLM."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json=payload,
            )
            
            if response.status_code != 200:
                logger.error(f"Ollama error (status {response.status_code}): {response.text}")
                
            response.raise_for_status()
            data = response.json()
            return data.get("response", "")

    async def generate_json(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.1,
    ) -> Any:
        """Generate structured JSON output from the LLM."""
        # Add JSON instruction to system prompt
        json_system = (
            f"{system}\n\n"
            "CRITICAL: You MUST respond with valid JSON only. "
            "No markdown, no explanation, no code fences. Just the JSON."
        )

        raw = await self.generate(prompt, system=json_system, temperature=temperature)

        # Parse JSON from response — handle common LLM quirks
        return self._parse_json(raw)

    @staticmethod
    def _parse_json(text: str) -> Any:
        """Parse JSON from LLM output, handling common formatting issues."""
        text = text.strip()

        # Try to find JSON block in the text
        if "```" in text:
            import re
            json_match = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
            if json_match:
                content = json_match.group(1).strip()
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    text = content # Fallback to trying bracket search on this content

        # Try direct parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try to find JSON array or object in the text
        for start_char, end_char in [("[", "]"), ("{", "}")]:
            start = text.find(start_char)
            end = text.rfind(end_char)
            if start != -1 and end != -1 and end > start:
                try:
                    return json.loads(text[start:end + 1])
                except json.JSONDecodeError:
                    continue

        logger.warning(f"Failed to parse JSON from LLM output: {text[:200]}")
        return []
