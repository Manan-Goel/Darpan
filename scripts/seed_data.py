"""
Darpan — Data Seeding Script
Seeds the system with sample data for development and demonstration.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Ensure the project root is on sys.path so top-level packages are importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("darpan.seed")


# Sample documents for seeding
SAMPLE_DOCUMENTS = [
    {
        "title": "US-China Trade War Escalation",
        "content": (
            "The United States has imposed additional tariffs on Chinese imports worth $200 billion, "
            "escalating the ongoing trade war between the two largest economies. China has retaliated "
            "with counter-tariffs on American agricultural products, affecting soybean and corn exports. "
            "The World Trade Organization has called for both parties to engage in dialogue. "
            "The European Union has expressed concern about the impact on global supply chains. "
            "Technology companies like Apple and Huawei are caught in the crossfire, with new "
            "restrictions on semiconductor exports. The International Monetary Fund warns that "
            "prolonged trade tensions could reduce global GDP growth by 0.5 percentage points."
        ),
        "domain": "economics",
        "source": "seed:sample",
    },
    {
        "title": "NATO Summit Addresses Eastern European Security",
        "content": (
            "NATO leaders met in Vilnius to discuss enhanced security measures for Eastern European "
            "member states. The alliance agreed to deploy additional troops to Poland and the Baltic "
            "states in response to growing tensions with Russia. President Biden reaffirmed the US "
            "commitment to Article 5 collective defense. Germany announced a significant increase to "
            "its defense budget, reaching the 2% GDP target. Turkey expressed concerns about Nordic "
            "NATO expansion. Ukraine's bid for membership was discussed, with allies divided on timeline."
        ),
        "domain": "geopolitics",
        "source": "seed:sample",
    },
    {
        "title": "AI Regulation: EU Passes Comprehensive AI Act",
        "content": (
            "The European Union has passed the AI Act, the world's first comprehensive regulatory "
            "framework for artificial intelligence. The legislation classifies AI systems by risk level "
            "and imposes strict requirements on high-risk applications including facial recognition, "
            "autonomous vehicles, and medical diagnostics. Companies like Microsoft, Google, and Meta "
            "must comply within two years. The United States has taken a different approach, favoring "
            "industry self-regulation. China has implemented its own AI governance framework focusing "
            "on algorithmic transparency. The OECD has published guidelines for responsible AI development."
        ),
        "domain": "technology",
        "source": "seed:sample",
    },
    {
        "title": "Climate Summit: New Pledges for Carbon Reduction",
        "content": (
            "At COP29, over 190 nations pledged new commitments to reduce carbon emissions. India "
            "announced a target to achieve net-zero by 2070, while Brazil committed to ending illegal "
            "deforestation in the Amazon by 2030. The Green Climate Fund received record pledges of "
            "$12 billion from developed nations. Small island states demanded a loss and damage fund "
            "for nations most affected by rising sea levels. Saudi Arabia resisted calls to phase out "
            "fossil fuels. The Paris Agreement temperature targets were reaffirmed, with scientists "
            "warning that current trajectories exceed the 1.5°C threshold."
        ),
        "domain": "climate",
        "source": "seed:sample",
    },
    {
        "title": "Global Semiconductor Supply Chain Restructuring",
        "content": (
            "TSMC has announced a $40 billion investment to build new fabrication plants in Arizona, "
            "as part of the US CHIPS Act initiative to reduce dependency on Asian semiconductor "
            "manufacturing. Samsung is expanding its Texas facilities, while Intel is building new "
            "fabs in Ohio. Japan has allocated $6.8 billion for domestic chip production, partnering "
            "with TSMC for a plant in Kumamoto. The Netherlands has restricted ASML exports of "
            "EUV lithography machines to China. These moves represent a fundamental shift in the "
            "global semiconductor supply chain, driven by national security concerns and geopolitical "
            "competition between the US and China."
        ),
        "domain": "technology",
        "source": "seed:sample",
    },
]


async def seed_data():
    """Seed the system with sample data."""
    from datetime import datetime, timezone
    from ingestion.base import RawDocument
    from processing.cleaner import TextCleaner
    from processing.chunker import TextChunker
    from processing.tagger import MetadataTagger
    from llm.summarizer import EmbeddingGenerator
    from storage.vector_store import VectorStore, VectorDocument
    from storage.metadata_store import MetadataStore
    from config.settings import settings

    settings.ensure_directories()

    cleaner = TextCleaner()
    chunker = TextChunker()
    tagger = MetadataTagger()
    embedder = EmbeddingGenerator()
    vector_store = VectorStore()
    metadata_store = MetadataStore()

    logger.info("=" * 50)
    logger.info("  Seeding Darpan with sample data...")
    logger.info("=" * 50)

    all_chunks = []

    for sample in SAMPLE_DOCUMENTS:
        doc = RawDocument(
            source=sample["source"],
            url=f"seed://sample/{sample['title'].lower().replace(' ', '-')}",
            title=sample["title"],
            content=sample["content"],
            timestamp=datetime.now(tz=timezone.utc),
            domain=sample["domain"],
        )

        # Process
        doc.content = cleaner.clean(doc.content)
        doc = tagger.tag(doc)

        # Store metadata
        metadata_store.store_document(
            doc_id=doc.doc_id,
            source=doc.source,
            url=doc.url,
            title=doc.title,
            domain=doc.domain,
            timestamp=doc.timestamp,
            metadata=doc.metadata,
        )

        # Chunk
        chunks = chunker.chunk(
            doc.content,
            doc_id=doc.doc_id,
            metadata={
                "source": doc.source,
                "domain": doc.domain,
                "title": doc.title,
                "url": doc.url,
                "timestamp": doc.timestamp.isoformat(),
            },
        )
        all_chunks.extend(chunks)
        logger.info(f"  [OK] {doc.title}: {len(chunks)} chunks")

    # Embed and index
    if all_chunks:
        texts = [c.text for c in all_chunks]
        embeddings = embedder.embed(texts)

        vector_docs = [
            VectorDocument(
                doc_id=chunk.doc_id,
                chunk_id=chunk.chunk_id,
                text=chunk.text,
                embedding=emb,
                metadata=chunk.metadata,
            )
            for chunk, emb in zip(all_chunks, embeddings)
        ]
        vector_store.add(vector_docs)
        vector_store.save()
        logger.info(f"\n  [OK] Indexed {len(vector_docs)} vectors in FAISS")

    # Try LLM extraction if Ollama is available
    try:
        from llm.client import OllamaClient
        from llm.extractor import EntityRelationshipExtractor
        from graph.builder import GraphBuilder
        from graph.schema import initialize_schema
        from storage.neo4j_store import Neo4jStore

        client = OllamaClient()
        if await client.is_available():
            logger.info("\n  [LLM] Ollama available -- running LLM extraction...")
            extractor = EntityRelationshipExtractor(llm_client=client)

            store = Neo4jStore()
            if await store.is_available():
                await initialize_schema()
                builder = GraphBuilder(neo4j_store=store)

                for chunk in all_chunks[:10]:  # Limit for seed
                    result = await extractor.extract(chunk.text, chunk_id=chunk.chunk_id)
                    if result.entities:
                        await builder.build_from_extraction(
                            result,
                            doc_id=chunk.doc_id,
                            timestamp=datetime.now(tz=timezone.utc),
                        )

                graph_stats = await store.get_stats()
                logger.info(f"  [OK] Graph: {graph_stats['nodes']} nodes, {graph_stats['relationships']} relationships")
                await store.close()
            else:
                logger.warning("  [WARN] Neo4j unavailable -- skipping graph building")
        else:
            logger.warning("  [WARN] Ollama unavailable -- skipping LLM extraction")
    except Exception as e:
        logger.warning(f"  [WARN] LLM/Graph seeding skipped: {e}")

    logger.info(f"\n{'=' * 50}")
    logger.info(f"  Seeding complete!")
    logger.info(f"  Documents: {len(SAMPLE_DOCUMENTS)}")
    logger.info(f"  Chunks: {len(all_chunks)}")
    logger.info(f"{'=' * 50}")


if __name__ == "__main__":
    asyncio.run(seed_data())
