# ◈ Darpan — AI-Powered Global Ontology Engine

**Darpan** (दर्पण, "mirror") is a production-grade intelligence platform that transforms fragmented global data into a dynamic, queryable knowledge graph. It ingests geopolitical, economic, defense, technology, climate, and social data — then enables **Graph RAG-powered semantic search**, **multi-hop reasoning**, and **early signal detection**.

```
Raw Data → Structured Knowledge → Connected Graph → Contextual Intelligence → Actionable Insightw
```

---

## ✨ Features

- **Multi-source Ingestion** — RSS feeds, World Bank API, GDELT, REST Countries, local PDFs
- **LLM-powered Extraction** — Entity and relationship extraction using local Ollama (Mistral/Llama)
- **Knowledge Graph** — Neo4j-backed time-aware graph with ontology schema
- **Graph RAG** — Hybrid vector + graph retrieval for explainable answers
- **Signal Detection** — Trend analysis, conflict clusters, emerging relationships
- **Premium UI** — Dark-mode interface with D3.js interactive graph visualization

---

## 🏗️ Architecture

```
Data Sources  →  Ingestion  →  Processing  →  LLM Extraction  →  Neo4j + FAISS
                                                                      ↓
                  User UI  ←  Agent  ←  Graph RAG  ←  Prediction Layer
```

| Layer | Tech |
|-------|------|
| LLM | Ollama (Llama 3.2) |
| Knowledge Graph | Neo4j Community |
| Vector DB | FAISS |
| Embeddings | sentence-transformers (MiniLM) |
| Orchestration | Custom agent + Hybrid Search |
| API | FastAPI |
| Frontend | React, Vite, Tailwind CSS, Lucide |
| Visualization | D3.js |

---

## 🚀 Quick Start

### Prerequisites

1. **Python 3.11+**
2. **Neo4j** — [Download](https://neo4j.com/download/) or use Docker
3. **Ollama** — [Install](https://ollama.ai/) and pull a model:
   ```bash
   ollama pull mistral
   ```

### Setup

```bash
# Clone and enter
cd Darpan

# Create virtual environment
python -m venv venv
venv\Scripts\activate         # Windows
# source venv/bin/activate    # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Copy environment config
copy .env.example .env        # Windows
# cp .env.example .env        # macOS/Linux
```

### Run

#### 1. Backend
```bash
python -m ui.app
```
Starts FastAPI on **http://localhost:8000**.

#### 2. Frontend
```bash
cd Darpan-main
npm install
npm run dev
```
Starts Vite dev server on **http://localhost:5173**.

---

## 🐳 Docker Deployment

```bash
docker-compose up -d
```

This starts:
- **Neo4j** on ports 7474 (browser) and 7687 (bolt)
- **Darpan** on port 8000

> **Note**: Ollama must run on the host. The container connects via `host.docker.internal`.

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Web UI |
| `POST` | `/api/query` | Natural language query |
| `GET` | `/api/graph/{entity}` | Entity subgraph (D3.js data) |
| `GET` | `/api/insights` | Trending entities + crisis indicators |
| `POST` | `/api/ingest` | Trigger data ingestion pipeline |
| `GET` | `/api/stats` | System statistics |
| `GET` | `/api/health` | Health check |

### Example Query

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the major economic tensions between the US and China?"}'
```

---

## 📁 Project Structure

```
Darpan/
├── config/settings.py          # Central configuration
├── ingestion/                  # Data ingestion (RSS, APIs, documents)
├── processing/                 # Text cleaning, chunking, tagging
├── llm/                        # Ollama client, extraction, prompts
├── graph/                      # Neo4j schema, builder, entity resolution
├── storage/                    # Neo4j, FAISS, SQLite connectors
├── retrieval/                  # Vector search, graph search, hybrid RAG
├── orchestration/              # Agent, tool definitions
├── prediction/                 # Trend detection, graph signals, scenarios
├── ui/                         # FastAPI app + static frontend
├── scripts/                    # Pipeline runner, seed data
├── docker-compose.yml
└── requirements.txt
```

---

## 🧠 Knowledge Graph Schema

**Entities**: Country, Organization, Person, Event, Policy, Technology, Indicator

**Relationships**: AFFECTS, TRADES_WITH, CONFLICTS_WITH, DEPENDS_ON, INFLUENCES, SANCTIONS, ALLIED_WITH, COMPETES_WITH, FUNDS, REGULATES

All relationships carry `confidence`, `evidence`, and temporal properties.

---

## ⚠️ Limitations

| Limitation | Mitigation |
|-----------|-----------|
| LLM hallucination | Confidence scoring + evidence linking |
| Entity resolution errors | Embedding + fuzzy + LLM disambiguation |
| Ollama resource usage | Batch processing, async, quantized models |
| Free API rate limits | Caching, scheduled ingestion intervals |

---

## 📄 License

MIT License. Use responsibly.
