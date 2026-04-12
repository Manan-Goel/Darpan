"""
Darpan — Text Cleaner
Cleans and normalizes raw text content for downstream processing.
"""

import re
import unicodedata
import logging

from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class TextCleaner:
    """Cleans raw text: removes HTML, normalizes whitespace, filters boilerplate."""

    # Common boilerplate patterns to remove
    BOILERPLATE_PATTERNS = [
        r"cookie\s*policy",
        r"subscribe\s*to\s*our\s*newsletter",
        r"click\s*here\s*to\s*read\s*more",
        r"share\s*(this|on)\s*(facebook|twitter|linkedin)",
        r"all\s*rights\s*reserved",
        r"terms\s*(of|and)\s*(service|use|conditions)",
        r"privacy\s*policy",
        r"©\s*\d{4}",
    ]

    def __init__(self):
        self._boilerplate_regex = re.compile(
            "|".join(self.BOILERPLATE_PATTERNS), re.IGNORECASE
        )

    def clean(self, text: str) -> str:
        """Full cleaning pipeline."""
        text = self.strip_html(text)
        text = self.normalize_unicode(text)
        text = self.remove_boilerplate(text)
        text = self.normalize_whitespace(text)
        text = self.remove_urls(text)
        return text.strip()

    @staticmethod
    def strip_html(text: str) -> str:
        """Remove HTML tags and extract plain text."""
        if "<" in text and ">" in text:
            soup = BeautifulSoup(text, "lxml")
            # Remove script and style elements
            for element in soup(["script", "style", "nav", "footer", "header"]):
                element.decompose()
            text = soup.get_text(separator=" ")
        return text

    @staticmethod
    def normalize_unicode(text: str) -> str:
        """Normalize Unicode characters to their canonical form."""
        text = unicodedata.normalize("NFKC", text)
        # Replace common special characters
        replacements = {
            "\u2018": "'", "\u2019": "'",  # Smart quotes
            "\u201c": '"', "\u201d": '"',
            "\u2013": "-", "\u2014": "-",  # Dashes
            "\u2026": "...",               # Ellipsis
            "\xa0": " ",                   # Non-breaking space
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        return text

    def remove_boilerplate(self, text: str) -> str:
        """Remove common web boilerplate text."""
        lines = text.split("\n")
        cleaned_lines = [
            line for line in lines
            if not self._boilerplate_regex.search(line)
        ]
        return "\n".join(cleaned_lines)

    @staticmethod
    def normalize_whitespace(text: str) -> str:
        """Collapse multiple whitespace characters."""
        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text

    @staticmethod
    def remove_urls(text: str) -> str:
        """Remove standalone URLs (preserve them in metadata instead)."""
        return re.sub(r"https?://\S+", "", text)

    @staticmethod
    def is_english(text: str) -> bool:
        """Quick heuristic check if text is primarily English."""
        try:
            from langdetect import detect
            return detect(text[:500]) == "en"
        except Exception:
            # Fallback: check ASCII ratio
            ascii_chars = sum(1 for c in text if ord(c) < 128)
            return (ascii_chars / max(len(text), 1)) > 0.8
