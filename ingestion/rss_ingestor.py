"""
Darpan — RSS Feed Ingestor
Ingests articles from configurable RSS feeds using feedparser.
"""

import logging
from datetime import datetime, timezone
from time import mktime

import feedparser
import httpx

from ingestion.base import BaseIngestor, RawDocument
from config.settings import settings

logger = logging.getLogger(__name__)


class RSSIngestor(BaseIngestor):
    """Ingests articles from RSS feeds."""

    def __init__(self, feeds: list[dict] | None = None):
        self.feeds = feeds or settings.rss_feeds

    def source_name(self) -> str:
        return "rss"

    async def ingest(self) -> list[RawDocument]:
        documents = []
        for feed_config in self.feeds:
            url = feed_config["url"]
            domain = feed_config.get("domain", "unknown")
            try:
                docs = await self._fetch_feed(url, domain)
                documents.extend(docs)
                logger.info(f"RSS: Ingested {len(docs)} articles from {url}")
            except Exception as e:
                logger.error(f"RSS: Failed to fetch {url}: {e}")
        return documents

    async def _fetch_feed(self, url: str, domain: str) -> list[RawDocument]:
        """Fetch and parse a single RSS feed."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, follow_redirects=True)
            response.raise_for_status()

        feed = feedparser.parse(response.text)
        documents = []

        for entry in feed.entries:
            try:
                # Extract publication date
                published = self._parse_date(entry)

                # Extract content — try content field, then summary, then description
                content = ""
                if hasattr(entry, "content") and entry.content:
                    content = entry.content[0].get("value", "")
                elif hasattr(entry, "summary"):
                    content = entry.summary
                elif hasattr(entry, "description"):
                    content = entry.description

                if not content.strip():
                    continue

                doc = RawDocument(
                    source=f"rss:{feed.feed.get('title', url)[:30]}",
                    url=entry.get("link", url),
                    title=entry.get("title", "Untitled"),
                    content=content,
                    timestamp=published,
                    domain=domain,
                    metadata={
                        "feed_url": url,
                        "author": entry.get("author", ""),
                        "tags": [t.get("term", "") for t in entry.get("tags", [])],
                    },
                )
                documents.append(doc)
            except Exception as e:
                logger.warning(f"RSS: Skipping entry: {e}")

        return documents

    @staticmethod
    def _parse_date(entry) -> datetime:
        """Parse date from various RSS date formats."""
        for attr in ("published_parsed", "updated_parsed", "created_parsed"):
            parsed = getattr(entry, attr, None)
            if parsed:
                return datetime.fromtimestamp(mktime(parsed), tz=timezone.utc)
        return datetime.now(tz=timezone.utc)
