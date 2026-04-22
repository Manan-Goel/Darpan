"""
Darpan — FastAPI Application
Main web server serving the API and the frontend UI.
"""

import asyncio
import json
import logging
import sys
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from config.settings import settings
from ui.mock_data import MOCK_RESPONSES


logger = logging.getLogger(__name__)

# ── Request/Response Models ────────────────────────────────────────

class QueryRequest(BaseModel):
    query: str
    top_k: int = 8

class IngestRequest(BaseModel):
    skip_llm: bool = False


# ── App Lifespan ──────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown."""
    settings.ensure_directories()
    logger.info("Darpan starting up...")
    
    # Start APScheduler
    from apscheduler.schedulers.asyncio import AsyncIOScheduler
    from scripts.run_pipeline import run_full_pipeline
    
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        run_full_pipeline, 
        'interval', 
        minutes=settings.ingestion_interval_minutes,
        kwargs={"skip_llm": False},
        id='darpan_ingestion',
        replace_existing=True,
        max_instances=1
    )
    scheduler.start()
    logger.info(f"APScheduler started (Interval: {settings.ingestion_interval_minutes}m, max_instances=1)")

    # Start Document Watcher
    try:
        from ingestion.document_ingestor import DocumentWatcher
        watcher = DocumentWatcher(loop=asyncio.get_running_loop())
        watcher.start()
    except Exception as e:
        logger.error(f"Failed to start DocumentWatcher: {e}")
        watcher = None

    yield
    
    logger.info("Darpan shutting down...")
    if watcher:
        watcher.stop()
    scheduler.shutdown()


# ── FastAPI App ───────────────────────────────────────────────────

app = FastAPI(
    title="Darpan — Global Ontology Engine",
    description="AI-powered intelligence platform for global knowledge graph exploration",
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
STATIC_DIR = Path(__file__).parent / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# ── Routes ────────────────────────────────────────────────────────

@app.get("/")
async def serve_ui():
    """Serve the main UI."""
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return JSONResponse({"message": "Darpan API is running. UI not found."})


@app.post("/api/query")
async def handle_query(request: QueryRequest):
    """Process a natural language query through the intelligence pipeline."""
    query_text = request.query.lower()
    
    # ── Mock Interception ──────────────────────────────────────────
    # Map keywords to mock response keys
    keyword_map = {
        "tech": "tech", "semiconductor": "tech", "ai": "tech", "chip": "tech",
        "conflict": "conflict", "war": "conflict", "global conflict": "conflict",
        "red sea": "conflict", "middle east": "conflict",
        "supply chain": "supply_chain", "logistics": "supply_chain", "trade": "supply_chain",
        "energy": "energy", "fuel": "energy", "lithium": "energy", "oil": "energy"
    }
    
    for kw, mock_key in keyword_map.items():
        if kw in query_text:
            logger.info(f"Mocking response for keyword: '{kw}'")
            return JSONResponse(MOCK_RESPONSES[mock_key])
    
    # ── Real Intelligence Pipeline ──────────────────────────────────
    try:
        from orchestration.agent import DarpanAgent

        agent = DarpanAgent()
        result = await agent.query(request.query)
        return JSONResponse(result)

    except Exception as e:
        logger.error(f"Query failed: {e}")
        return JSONResponse(
            {
                "query": request.query,
                "answer": f"Unable to process query. Error: {str(e)}",
                "sources": [],
                "graph_data": {"nodes": [], "links": []},
                "confidence": "low",
                "error": str(e),
            },
            status_code=500,
        )


@app.get("/api/graph/{entity_name}")
async def get_entity_graph(entity_name: str, depth: int = 2):
    """Get the subgraph around an entity for visualization."""
    try:
        from retrieval.graph_search import GraphSearch

        search = GraphSearch()
        results = await search.get_subgraph(entity_name, depth=depth, limit=50)

        # Format for D3.js
        nodes = {}
        links = []
        for r in results:
            src = r.get("source", "")
            tgt = r.get("target", "")
            if src and src not in nodes:
                nodes[src] = {"id": src, "type": r.get("source_type", "Entity")}
            if tgt and tgt not in nodes:
                nodes[tgt] = {"id": tgt, "type": r.get("target_type", "Entity")}
            if src and tgt:
                links.append({
                    "source": src,
                    "target": tgt,
                    "relationship": r.get("relationship", ""),
                    "confidence": r.get("confidence", 0.5),
                })

        return JSONResponse({
            "entity": entity_name,
            "nodes": list(nodes.values()),
            "links": links,
        })

    except Exception as e:
        logger.error(f"Graph retrieval failed: {e}")
        return JSONResponse({"entity": entity_name, "nodes": [], "links": [], "error": str(e)})


@app.get("/api/insights")
async def get_insights():
    """Get latest intelligence signals and insights."""
    try:
        from prediction.trend_detector import TrendDetector
        from prediction.graph_signals import GraphSignalAnalyzer

        trends = TrendDetector()
        signals = GraphSignalAnalyzer()

        trending = await trends.detect_trending_entities(limit=10)
        crisis = await signals.get_crisis_indicators()

        return JSONResponse({
            "trending_entities": trending,
            "crisis_indicators": crisis,
            "generated_at": datetime.now(tz=timezone.utc).isoformat(),
        })

    except Exception as e:
        logger.error(f"Insights retrieval failed: {e}")
        return JSONResponse({
            "trending_entities": [],
            "crisis_indicators": {"tension_level": "unknown"},
            "error": str(e),
        })


@app.post("/api/ingest")
async def trigger_ingestion(request: IngestRequest):
    """Trigger a manual data ingestion pipeline run."""
    try:
        from scripts.run_pipeline import run_full_pipeline

        # Run in background to not block the response
        asyncio.create_task(run_full_pipeline(skip_llm=request.skip_llm))

        return JSONResponse({
            "status": "started",
            "message": "Ingestion pipeline started in the background.",
            "skip_llm": request.skip_llm,
        })

    except Exception as e:
        logger.error(f"Ingestion trigger failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats")
async def get_stats():
    """Get system statistics."""
    stats = {
        "status": "running",
        "timestamp": datetime.now(tz=timezone.utc).isoformat(),
        "graph": {"nodes": 0, "relationships": 0},
        "vectors": 0,
        "documents": {"total": 0, "processed": 0},
    }

    try:
        from storage.neo4j_store import Neo4jStore
        store = Neo4jStore()
        stats["graph"] = await store.get_stats()
    except Exception:
        pass

    try:
        from storage.vector_store import VectorStore
        vs = VectorStore()
        stats["vectors"] = vs.count
    except Exception:
        pass

    try:
        from storage.metadata_store import MetadataStore
        ms = MetadataStore()
        stats["documents"] = ms.get_stats()
    except Exception:
        pass

    return JSONResponse(stats)


# ── Statics & SPA Routing ─────────────────────────────────────
# This handles serving the built React frontend from the backend
try:
    # Build directory path
    build_dir = Path(__file__).parent.parent / "Darpan-main" / "dist"
    
    if (build_dir / "assets").exists():
        app.mount("/assets", StaticFiles(directory=str(build_dir / "assets")), name="assets")
        
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """Serve the React SPA for any non-API route."""
        # If it's an API route, let FastAPI handle it normally (should have been caught above)
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404)
            
        file_path = build_dir / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))
            
        # Fallback to index.html for SPA routing
        index_file = build_dir / "index.html"
        if index_file.exists():
            return FileResponse(str(index_file))
            
        return JSONResponse({"status": "error", "message": "UI Build not found"}, status_code=200)

except Exception as e:
    logger.warning(f"Static serving setup failed: {e}")

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return JSONResponse({"status": "healthy", "service": "darpan"})


# ── Run ──────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    )

    uvicorn.run(
        "ui.app:app",
        host=settings.host,
        port=settings.port,
        reload=True,
    )
