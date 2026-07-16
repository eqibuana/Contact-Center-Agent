# Contact Center AI Agent

A multilingual (Bahasa Indonesia / English) RAG-based contact center assistant, built for Permata Bank. Customers ask a question, the system detects the language, retrieves relevant knowledge-base documents, and generates a cited answer in the same language — with automatic escalation when no relevant information is found.

## Architecture

Four services, orchestrated with Docker Compose:

```
Customer
   │
   ▼
Streamlit UI (port 8501)
   │
   ▼
Agent Service — FastAPI + LangGraph (port 9000)
   │
   ├── 1. Detect language (langdetect)
   ├── 2. Retrieve — expand query with an LLM, then search the vector API
   └── 3. Generate — answer in the customer's language, with [n] citations
         │
         ▼
Vector API — FastAPI (port 8000)
         │
         ▼
FAISS index (multilingual sentence-transformer embeddings)
```

A fourth service, **ingestion**, runs once to build the FAISS index from files dropped in `knowledge_store/raw/` before `vector-api` starts.

## Project structure

```
├── agent_backend/          # LangGraph RAG agent (FastAPI, port 9000)
│   ├── main.py              # /chat endpoint
│   ├── graph_agent.py       # graph: language_detect → retrieve → generate
│   ├── language_detect.py   # langdetect-based language node
│   ├── retrieve_node.py     # LLM query expansion + FAISS search via vector API
│   ├── generate_node.py     # answer generation (Groq/Llama), citations, escalation
│   └── state.py             # LangGraph shared state (TypedDict)
│
├── backend/                 # Ingestion + vector search (FastAPI, port 8000)
│   ├── ingestion_engine.py  # walks knowledge_store/raw, builds the index
│   ├── file_loader.py       # loads PDF/DOCX/PPTX/XLSX/HTML via `unstructured`
│   ├── chunk_engine.py      # language-aware chunking (ID/EN separators)
│   ├── vectore_store.py     # embeds chunks, saves FAISS index
│   └── api.py                # /search endpoint over the FAISS index
│
├── ui/
│   └── agent_chat_ui.py      # Streamlit chat UI, calls the agent service
│
├── knowledge_store/          # mounted volume: raw docs in, FAISS index out
├── logs/                     # chat history (current + archived sessions)
├── docker/Dockerfile         # shared image for all four services
├── docker-compose.yml
└── requirements.txt
```

## Tech stack

- **FastAPI** — vector API and agent API
- **LangGraph** — orchestrates the retrieve → generate pipeline as a state graph
- **LangChain** + **Groq** (`llama-3.3-70b-versatile`) — query expansion and answer generation
- **HuggingFace embeddings** (`paraphrase-multilingual-MiniLM-L12-v2`) + **FAISS** — vector search
- **unstructured** — parses PDF/DOCX/PPTX/HTML/XLSX source documents
- **langdetect** — language detection
- **Streamlit** — chat UI

## Running it

```bash
docker compose up --build
```

- UI: `http://localhost:8501`
- Agent API: `http://localhost:9000`
- Vector API: `http://localhost:8000`

Startup order is enforced by `docker-compose.yml`: `ingestion` builds the FAISS index first, `vector-api` waits on it and exposes a `/health` check, `agent-service` waits for `vector-api` to be healthy, and `ui` waits for `agent-service`.

To index your own documents, drop files into `knowledge_store/raw/` before the first `docker compose up` (or re-run the `ingestion` service afterward).

## Environment variables

| Variable | Used by | Purpose |
|---|---|---|
| `GROQ_API_KEY` | agent_backend | Groq LLM calls (query expansion + generation) |
| `VECTOR_API_URL` | agent_backend | Vector API base URL (defaults to `http://vector-api:8000`) |
| `AGENT_URL` | ui | Agent service base URL (defaults to `http://agent-service:9000`) |

## API reference

**Agent service** (`:9000`)
- `GET /` — health/status
- `POST /chat` — `{"query": "..."}` → `{"question", "answer", "sources"}`

**Vector API** (`:8000`)
- `GET /` — status
- `GET /health` — health check (used by Compose)
- `GET /search?query=...` — top-5 FAISS matches with `content` + `metadata`

## Notes for whoever picks this up next

- **`GROQ_API_KEY` is hardcoded as a fallback default** in `agent_backend/retrieve_node.py` and `agent_backend/generate_node.py`, and this repo has already been pushed to GitHub (`eqibuana/contact_center`). That key should be treated as compromised — rotate it in the Groq console and remove the hardcoded fallback, passing the key only via environment variable / Docker secret.
- There's no `.gitignore` yet, so `__pycache__/`, `knowledge_store/`, and `logs/` are all tracked. Worth excluding before the next commit.
- `agent_backend/main.py`, `retrieve_node.py`, and `generate_node.py` all carry large blocks of commented-out earlier versions (prompt iterations, alternate response shapes). Safe to delete once the current version is confirmed stable — they're preserved in git history regardless.
- `knowledge_store/raw/` is currently empty locally, so there's no FAISS index until you run ingestion against real documents.
