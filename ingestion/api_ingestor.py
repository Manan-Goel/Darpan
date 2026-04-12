"""
Darpan — Public API Ingestor
Ingests structured data from free public APIs:
  - World Bank API (economic indicators)
  - GDELT API (global events)
  - REST Countries (country metadata)
"""

import logging
from datetime import datetime, timezone

import httpx
from bs4 import BeautifulSoup

from ingestion.base import BaseIngestor, RawDocument

logger = logging.getLogger(__name__)


class WorldBankIngestor(BaseIngestor):
    """Ingests economic indicator data from the World Bank API."""

    BASE_URL = "https://api.worldbank.org/v2"
    INDICATORS = {
        "NY.GDP.MKTP.CD": "GDP (current US$)",
        "FP.CPI.TOTL.ZG": "Inflation, consumer prices (annual %)",
        "SL.UEM.TOTL.ZS": "Unemployment (% of total labor force)",
        "NE.TRD.GNFS.ZS": "Trade (% of GDP)",
        "BX.KLT.DINV.CD.WD": "Foreign direct investment, net inflows (BoP, current US$)",
    }

    def source_name(self) -> str:
        return "api:worldbank"

    async def ingest(self) -> list[RawDocument]:
        documents = []
        async with httpx.AsyncClient(timeout=30.0) as client:
            for code, name in self.INDICATORS.items():
                try:
                    docs = await self._fetch_indicator(client, code, name)
                    documents.extend(docs)
                except Exception as e:
                    logger.error(f"WorldBank: Error fetching {code}: {e}")
        logger.info(f"WorldBank: Ingested {len(documents)} indicator records")
        return documents

    async def _fetch_indicator(
        self, client: httpx.AsyncClient, indicator_code: str, indicator_name: str
    ) -> list[RawDocument]:
        url = f"{self.BASE_URL}/country/all/indicator/{indicator_code}"
        params = {
            "format": "json",
            "per_page": 100,
            "date": "2020:2025",
            "source": 2,
        }

        response = await client.get(url, params=params, follow_redirects=True)
        response.raise_for_status()
        data = response.json()

        if not data or len(data) < 2 or not data[1]:
            return []

        documents = []
        for record in data[1]:
            if record.get("value") is None:
                continue

            country = record.get("country", {}).get("value", "Unknown")
            year = record.get("date", "Unknown")
            value = record["value"]

            content = (
                f"{indicator_name} for {country} in {year}: {value:,.2f}. "
                f"Indicator code: {indicator_code}. "
                f"Source: World Bank Open Data."
            )

            doc = RawDocument(
                source="api:worldbank",
                url=f"https://data.worldbank.org/indicator/{indicator_code}",
                title=f"{indicator_name} — {country} ({year})",
                content=content,
                timestamp=datetime(int(year), 1, 1, tzinfo=timezone.utc) if year.isdigit() else datetime.now(tz=timezone.utc),
                domain="economics",
                metadata={
                    "indicator_code": indicator_code,
                    "indicator_name": indicator_name,
                    "country": country,
                    "country_code": record.get("countryiso3code", ""),
                    "year": year,
                    "value": value,
                    "unit": record.get("unit", ""),
                },
            )
            documents.append(doc)

        return documents


class GDELTIngestor(BaseIngestor):
    """Ingests global event data from GDELT's GKG (Global Knowledge Graph) API."""

    BASE_URL = "https://api.gdeltproject.org/api/v2/doc/doc"

    def source_name(self) -> str:
        return "api:gdelt"

    async def ingest(self) -> list[RawDocument]:
        documents = []
        queries = [
            ("geopolitical conflict", "geopolitics"),
            ("economic sanctions trade", "economics"),
            ("military defense security", "defense"),
            ("artificial intelligence technology", "technology"),
            ("climate change environment", "climate"),
        ]

        async with httpx.AsyncClient(timeout=30.0) as client:
            for query, domain in queries:
                try:
                    docs = await self._fetch_articles(client, query, domain)
                    documents.extend(docs)
                except Exception as e:
                    logger.error(f"GDELT: Error fetching '{query}': {e}")

        logger.info(f"GDELT: Ingested {len(documents)} articles")
        return documents

    async def _fetch_articles(
        self, client: httpx.AsyncClient, query: str, domain: str
    ) -> list[RawDocument]:
        import asyncio

        params = {
            "query": query,
            "mode": "artlist",
            "maxrecords": 25,
            "format": "json",
            "sort": "datedesc",
        }

        response = await client.get(self.BASE_URL, params=params, follow_redirects=True)
        response.raise_for_status()
        data = response.json()

        articles_data = data.get("articles", [])
        
        async def fetch_and_parse(article: dict) -> RawDocument | None:
            url = article.get("url", "")
            if not url:
                return None
                
            title = article.get("title", "Untitled")
            seendate = article.get("seendate", "")

            # Parse GDELT date format (YYYYMMDDTHHmmssZ)
            try:
                timestamp = datetime.strptime(seendate, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
            except (ValueError, TypeError):
                timestamp = datetime.now(tz=timezone.utc)

            # Set default content as fallback
            content = (
                f"{title}. "
                f"Source: {article.get('domain', 'unknown')}. "
                f"Language: {article.get('language', 'en')}. "
                f"Source country: {article.get('sourcecountry', 'unknown')}."
            )
            
            # Try to fetch actual article text using BeautifulSoup concurrently and offload to thread
            try:
                art_response = await client.get(url, timeout=10.0, follow_redirects=True)
                if art_response.status_code == 200:
                    def parse_html(html_text: str) -> str:
                        soup = BeautifulSoup(html_text, "html.parser")
                        paragraphs = soup.find_all("p")
                        return "\n".join([p.get_text() for p in paragraphs])
                        
                    full_text = await asyncio.to_thread(parse_html, art_response.text)
                    if full_text.strip() and len(full_text) > 100:
                        content = full_text
            except Exception as fetch_err:
                logger.debug(f"GDELT: Could not fetch full content for {url}: {fetch_err}")

            return RawDocument(
                source="api:gdelt",
                url=url,
                title=title,
                content=content,
                timestamp=timestamp,
                domain=domain,
                metadata={
                    "gdelt_domain": article.get("domain", ""),
                    "language": article.get("language", ""),
                    "source_country": article.get("sourcecountry", ""),
                    "tone": article.get("tone", 0),
                },
            )

        # Process all articles perfectly concurrently without CPU blocking
        docs = await asyncio.gather(*(fetch_and_parse(art) for art in articles_data))
        return [doc for doc in docs if doc is not None]


class RESTCountriesIngestor(BaseIngestor):
    """Ingests country metadata from REST Countries API."""

    BASE_URL = "https://restcountries.com/v3.1/all"

    def source_name(self) -> str:
        return "api:restcountries"

    async def ingest(self) -> list[RawDocument]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                self.BASE_URL,
                params={"fields": "name,capital,region,subregion,population,currencies,languages,borders,area,gini"},
                follow_redirects=True,
            )
            response.raise_for_status()
            countries = response.json()

        documents = []
        for country in countries:
            name = country.get("name", {}).get("common", "Unknown")
            capital = ", ".join(country.get("capital", ["N/A"]))
            region = country.get("region", "Unknown")
            subregion = country.get("subregion", "Unknown")
            population = country.get("population", 0)
            languages = ", ".join(country.get("languages", {}).values())
            borders = ", ".join(country.get("borders", []))

            content = (
                f"{name} is a country in {subregion}, {region}. "
                f"Capital: {capital}. Population: {population:,}. "
                f"Languages: {languages}. "
                f"Bordering countries: {borders or 'None (island/isolated)'}. "
                f"Area: {country.get('area', 0):,.0f} km²."
            )

            doc = RawDocument(
                source="api:restcountries",
                url=f"https://restcountries.com/v3.1/name/{name}",
                title=f"Country Profile: {name}",
                content=content,
                timestamp=datetime.now(tz=timezone.utc),
                domain="geopolitics",
                metadata={
                    "country_name": name,
                    "region": region,
                    "subregion": subregion,
                    "population": population,
                    "capital": capital,
                    "borders": country.get("borders", []),
                    "currencies": list(country.get("currencies", {}).keys()),
                },
            )
            documents.append(doc)

        logger.info(f"RESTCountries: Ingested {len(documents)} country profiles")
        return documents
