# Scaler Skills — Vector Databases

Interactive, hands-on lab environment for learning vector databases using real-world insurance use cases.

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+

### 1. Start Weaviate

```bash
docker-compose up -d
```

Wait ~30 seconds for the transformer model to load. Check health:

```bash
curl http://localhost:8080/v1/.well-known/ready
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Seed the Database

```bash
cd backend
python seed_data.py
```

### 4. Start the Lab

```bash
cd backend
uvicorn main:app --reload --port 8000
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

## Lab Modules

| # | Module | Duration | Topics |
|---|--------|----------|--------|
| 1 | What Are Vector Databases? | 15 min | Embeddings, semantic vs keyword search |
| 2 | Setting Up Weaviate & Schemas | 20 min | Connections, collections, properties |
| 3 | Loading Data & Embeddings | 20 min | Batch import, vector inspection |
| 4 | Semantic Search for Claims | 25 min | nearText, filters, hybrid search |
| 5 | Capstone: Claims Similarity Engine | 30 min | Duplicate detection, fraud flagging |

## Architecture

- **Backend**: FastAPI (Python) — serves lab content, executes user code, proxies Weaviate
- **Frontend**: Single HTML file — interactive lab UI with code editor, visualizations
- **Vector DB**: Weaviate with `text2vec-transformers` (all-MiniLM-L6-v2)
- **Data**: 200 synthetic insurance claims across Auto, Property, Liability, Health, Workers Comp

## Resetting the Lab

To reset all data and start fresh:

```bash
curl -X POST http://localhost:8000/api/weaviate/reset \
  -H "Content-Type: application/json" \
  -d '{"reload_data": true}'
```

To clear frontend progress, open browser DevTools and run: `localStorage.clear()`
