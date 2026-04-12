"""
Darpan — Entity & Relationship Extractor
Runs entity and relationship extraction via the local LLM.
"""

import logging
from dataclasses import dataclass, field

from llm.client import OllamaClient
from llm.prompts import (
    ENTITY_EXTRACTION_SYSTEM,
    ENTITY_EXTRACTION_PROMPT,
    RELATIONSHIP_EXTRACTION_SYSTEM,
    RELATIONSHIP_EXTRACTION_PROMPT,
)

logger = logging.getLogger(__name__)


@dataclass
class Entity:
    name: str
    type: str  # Country, Organization, Person, Event, Policy, Technology, Indicator
    description: str = ""


@dataclass
class Triple:
    entity1: str
    relationship: str
    entity2: str
    confidence: float = 0.0
    evidence: str = ""


@dataclass
class ExtractionResult:
    entities: list[Entity] = field(default_factory=list)
    triples: list[Triple] = field(default_factory=list)
    source_chunk_id: str = ""


class EntityRelationshipExtractor:
    """Extracts entities and relationships from text using an LLM."""

    VALID_ENTITY_TYPES = {
        "Country", "Organization", "Person", "Event",
        "Policy", "Technology", "Indicator",
    }
    VALID_RELATIONSHIPS = {
        "affects", "trades_with", "conflicts_with", "depends_on",
        "influences", "sanctions", "allied_with", "competes_with",
        "funds", "regulates",
    }

    def __init__(self, llm_client: OllamaClient | None = None):
        self.llm = llm_client or OllamaClient()

    async def extract(self, text: str, chunk_id: str = "") -> ExtractionResult:
        """Run full extraction pipeline: entities → relationships."""
        result = ExtractionResult(source_chunk_id=chunk_id)

        # Step 1: Extract entities
        entities = await self._extract_entities(text)
        result.entities = entities

        if not entities:
            logger.warning(f"No entities extracted from chunk {chunk_id}")
            return result

        # Step 2: Extract relationships using the found entities
        triples = await self._extract_relationships(text, entities)
        result.triples = triples

        logger.info(
            f"Extraction from {chunk_id}: "
            f"{len(entities)} entities, {len(triples)} triples"
        )
        return result

    async def _extract_entities(self, text: str) -> list[Entity]:
        """Extract entities from text using LLM."""
        prompt = ENTITY_EXTRACTION_PROMPT.format(text=text[:3000])  # Limit input size

        try:
            raw = await self.llm.generate_json(
                prompt=prompt,
                system=ENTITY_EXTRACTION_SYSTEM,
                temperature=0.1,
            )

            if not isinstance(raw, list):
                return []

            entities = []
            for item in raw:
                if not isinstance(item, dict):
                    continue
                name = item.get("name", "").strip()
                etype = item.get("type", "").strip()
                if name and etype in self.VALID_ENTITY_TYPES:
                    entities.append(Entity(
                        name=name,
                        type=etype,
                        description=item.get("description", ""),
                    ))

            return entities

        except Exception as e:
            logger.error(f"Entity extraction failed: {e}")
            return []

    async def _extract_relationships(
        self, text: str, entities: list[Entity]
    ) -> list[Triple]:
        """Extract relationships between entities using LLM."""
        entity_str = "\n".join(
            f"- {e.name} ({e.type}): {e.description}" for e in entities
        )

        prompt = RELATIONSHIP_EXTRACTION_PROMPT.format(
            entities=entity_str,
            text=text[:3000],
        )

        try:
            raw = await self.llm.generate_json(
                prompt=prompt,
                system=RELATIONSHIP_EXTRACTION_SYSTEM,
                temperature=0.1,
            )

            if not isinstance(raw, list):
                return []

            entity_names = {e.name.lower() for e in entities}
            triples = []

            for item in raw:
                if not isinstance(item, dict):
                    continue
                e1 = item.get("entity1", "").strip()
                rel = item.get("relationship", "").strip()
                e2 = item.get("entity2", "").strip()
                confidence = float(item.get("confidence", 0.5))

                if (
                    e1 and e2 and rel
                    and rel in self.VALID_RELATIONSHIPS
                    and e1.lower() in entity_names
                    and e2.lower() in entity_names
                ):
                    triples.append(Triple(
                        entity1=e1,
                        relationship=rel,
                        entity2=e2,
                        confidence=confidence,
                        evidence=item.get("evidence", ""),
                    ))

            return triples

        except Exception as e:
            logger.error(f"Relationship extraction failed: {e}")
            return []
