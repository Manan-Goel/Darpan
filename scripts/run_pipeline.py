"""
Darpan — Full Pipeline Runner
Orchestrates the complete data pipeline: Ingest → Process → Extract → Store.
"""

import asyncio
import logging
import sys
from datetime import datetime, timezone

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("darpan.pipeline")


async def run_ingestion() -> list:
    """Run all ingestion pipelines."""
    from ingestion.rss_ingestor import RSSIngestor
    from ingestion.api_ingestor import WorldBankIngestor, GDELTIngestor, RESTCountriesIngestor
    from ingestion.document_ingestor import DocumentIngestor

    all_docs = []
    ingestors = [
        RSSIngestor(),
        GDELTIngestor(),
        RESTCountriesIngestor(),
        DocumentIngestor(),
    ]

    for ingestor in ingestors:
        try:
            docs = await ingestor.ingest()
            all_docs.extend(docs)
            logger.info(f"✓ {ingestor.source_name()}: {len(docs)} documents")
        except Exception as e:
            logger.error(f"✗ {ingestor.source_name()}: {e}")

    return all_docs


async def run_processing(documents: list) -> list:
    """Process all documents: clean, chunk, tag."""
    from processing.cleaner import TextCleaner
    from processing.chunker import TextChunker
    from processing.tagger import MetadataTagger

    cleaner = TextCleaner()
    chunker = TextChunker()
    tagger = MetadataTagger()

    all_chunks = []

    for doc in documents:
        # Clean
        doc.content = cleaner.clean(doc.content)
        if len(doc.content.strip()) < 30:
            continue

        # Tag
        doc = tagger.tag(doc)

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
                **doc.metadata,
            },
        )
        all_chunks.extend(chunks)

    logger.info(f"✓ Processing: {len(documents)} docs → {len(all_chunks)} chunks")
    return all_chunks


async def run_extraction(chunks: list) -> list:
    """Run LLM extraction on all chunks."""
    from llm.client import OllamaClient
    from llm.extractor import EntityRelationshipExtractor

    client = OllamaClient()

    # Check if Ollama is available
    if not await client.is_available():
        logger.warning("⚠ Ollama is not available. Skipping LLM extraction.")
        logger.warning("  Please install Ollama and run: ollama pull mistral")
        return []

    extractor = EntityRelationshipExtractor(llm_client=client)
    results = []

    for i, chunk in enumerate(chunks):
        try:
            result = await extractor.extract(chunk.text, chunk_id=chunk.chunk_id)
            results.append((chunk, result))
            if (i + 1) % 10 == 0:
                logger.info(f"  Extracted {i + 1}/{len(chunks)} chunks...")
        except Exception as e:
            logger.error(f"  Extraction failed for {chunk.chunk_id}: {e}")

    total_entities = sum(len(r.entities) for _, r in results)
    total_triples = sum(len(r.triples) for _, r in results)
    logger.info(f"✓ Extraction: {total_entities} entities, {total_triples} triples")
    return results


async def run_graph_building(extraction_results: list):
    """Build the knowledge graph from extraction results."""
    from storage.neo4j_store import Neo4jStore
    from graph.schema import initialize_schema
    from graph.builder import GraphBuilder

    store = Neo4jStore()

    if not await store.is_available():
        logger.warning("⚠ Neo4j is not available. Skipping graph building.")
        logger.warning("  Please start Neo4j and check connection settings.")
        return

    # Initialize schema
    await initialize_schema()

    builder = GraphBuilder(neo4j_store=store)
    total_nodes = 0
    total_rels = 0

    for chunk, result in extraction_results:
        try:
            timestamp_str = chunk.metadata.get("timestamp", "")
            if timestamp_str:
                timestamp = datetime.fromisoformat(timestamp_str)
            else:
                timestamp = datetime.now(tz=timezone.utc)

            stats = await builder.build_from_extraction(
                result,
                doc_id=chunk.doc_id,
                timestamp=timestamp,
            )
            total_nodes += stats["nodes_created"]
            total_rels += stats["relationships_created"]
        except Exception as e:
            logger.error(f"  Graph build failed for {chunk.chunk_id}: {e}")

    logger.info(f"✓ Graph: {total_nodes} nodes, {total_rels} relationships created")
    await store.close()


async def run_vector_indexing(chunks: list):
    """Index chunks in the FAISS vector store."""
    from llm.summarizer import EmbeddingGenerator
    from storage.vector_store import VectorStore, VectorDocument

    embedder = EmbeddingGenerator()
    store = VectorStore()

    # Batch embed
    batch_size = 50
    total_indexed = 0

    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        texts = [c.text for c in batch]

        try:
            embeddings = embedder.embed(texts)

            docs = [
                VectorDocument(
                    doc_id=chunk.doc_id,
                    chunk_id=chunk.chunk_id,
                    text=chunk.text,
                    embedding=emb,
                    metadata=chunk.metadata,
                )
                for chunk, emb in zip(batch, embeddings)
            ]

            store.add(docs)
            total_indexed += len(docs)
        except Exception as e:
            logger.error(f"  Vector indexing batch failed: {e}")

    store.save()
    logger.info(f"✓ Vectors: {total_indexed} chunks indexed in FAISS")


async def run_metadata_storage(documents: list):
    """Store document metadata in SQLite."""
    from storage.metadata_store import MetadataStore

    store = MetadataStore()
    stored = 0

    for doc in documents:
        if not store.is_duplicate(doc.doc_id):
            store.store_document(
                doc_id=doc.doc_id,
                source=doc.source,
                url=doc.url,
                title=doc.title,
                domain=doc.domain,
                timestamp=doc.timestamp,
                metadata=doc.metadata,
            )
            stored += 1

    logger.info(f"✓ Metadata: {stored} new documents stored ({len(documents) - stored} duplicates skipped)")


async def run_full_pipeline(skip_llm: bool = False):
    """Run the complete pipeline from ingestion to graph building."""
    from config.settings import settings
    settings.ensure_directories()

    logger.info("=" * 60)
    logger.info("  DARPAN — Global Ontology Engine Pipeline")
    logger.info("=" * 60)

    start = datetime.now()

    # Step 1: Ingestion
    logger.info("\n📥 Step 1: Data Ingestion")
    documents = await run_ingestion()
    if not documents:
        logger.warning("No documents ingested. Exiting.")
        return

    # Step 2: Processing
    logger.info("\n⚙️ Step 2: Data Processing")
    chunks = await run_processing(documents)

    # Step 3: Metadata storage
    logger.info("\n💾 Step 3: Metadata Storage")
    await run_metadata_storage(documents)

    # Step 4: Vector indexing
    logger.info("\n🔍 Step 4: Vector Indexing")
    await run_vector_indexing(chunks)

    # Step 5: LLM Extraction (optional)
    if not skip_llm:
        logger.info("\n🧠 Step 5: LLM Extraction")
        extraction_results = await run_extraction(chunks)

        # Step 6: Graph Building
        if extraction_results:
            logger.info("\n🕸️ Step 6: Knowledge Graph Building")
            await run_graph_building(extraction_results)
    else:
        logger.info("\n⏭️ Steps 5-6: Skipped (--skip-llm flag)")

    elapsed = (datetime.now() - start).total_seconds()
    logger.info(f"\n{'=' * 60}")
    logger.info(f"  Pipeline completed in {elapsed:.1f}s")
    logger.info(f"  Documents: {len(documents)} | Chunks: {len(chunks)}")
    logger.info(f"{'=' * 60}")


if __name__ == "__main__":
    skip_llm = "--skip-llm" in sys.argv
    asyncio.run(run_full_pipeline(skip_llm=skip_llm))
