# Architecture.md — DocuMind-InnoViast

## High-Level Architecture

```
┌─────────────────────┐        HTTPS/JSON        ┌──────────────────────────┐
│   Vue 3 (Vite) SPA   │ ────────────────────────▶│   FastAPI Backend        │
│  - Chat UI           │◀──────────────────────── │   - /ingest              │
│  - KB Manager         │                          │   - /query               │
│  - Source citations   │                          │   - /documents           │
└─────────────────────┘                            └───────────┬──────────────┘
                                                                 │
                              ┌──────────────────────────────────┼───────────────────────────┐
                              ▼                                  ▼                            ▼
                    ┌──────────────────┐            ┌──────────────────────┐      ┌────────────────────┐
                    │  SQLite (metadata,│            │  FAISS index (local  │      │  Groq API           │
                    │  chat history)    │            │  vector store, on    │      │  (LLM generation)   │
                    │                   │            │  disk .index files)  │      │                     │
                    └──────────────────┘            └──────────────────────┘      └────────────────────┘
                                                                 ▲
                                                                 │
                                                   ┌─────────────────────────────┐
                                                   │ sentence-transformers        │
                                                   │ (all-MiniLM-L6-v2, local)    │
                                                   └─────────────────────────────┘
```

## Application Flow
1. User uploads a document via the Vue UI → `POST /ingest`.
2. FastAPI extracts text (PyMuPDF for PDF, plain read for TXT/MD), chunks it, embeds each chunk locally via MiniLM, and appends vectors to the FAISS index. Metadata (doc name, chunk text, chunk id, page) is written to SQLite.
3. User asks a question in chat → `POST /query`.
4. Backend embeds the query, retrieves top-k nearest chunks from FAISS, checks the similarity threshold.
   - If below threshold → return fallback message directly (no LLM call).
   - If above threshold → build a grounding-strict prompt with retrieved chunks + question, call Groq.
5. Groq response + source metadata returned to frontend; frontend renders answer with expandable source citations.
6. Chat turn (question, answer, sources, timestamp) persisted to SQLite for session history.

## Data Flow
`Upload → Extract → Chunk → Embed → FAISS.add() → SQLite.insert(metadata)`
`Query → Embed → FAISS.search(k) → threshold check → [fallback | Groq.generate(context)] → SQLite.insert(chat_turn) → Response`

## Authentication Flow
Out of scope for v1 (single-user local/demo deployment, per Non-goals). If added later: JWT-based auth on FastAPI with per-user `user_id` scoping on documents/FAISS namespaces — noted as a Future Feature, not implemented now.

## State Management
- **Frontend**: Vue 3 Composition API with a single `useChatStore` (Pinia) managing: message list, active knowledge-base document list, loading/error state, and selected-source-detail panel state.
- **Backend**: Stateless request handling; all durable state lives in SQLite (metadata/history) and the FAISS index file (vectors). No in-memory session state beyond a per-process embedding-model singleton (loaded once at startup).

## Folder Structure Tree
```
KnowledgeForge-InnoViast/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app entrypoint
│   │   ├── config.py                # env/config loading
│   │   ├── routers/
│   │   │   ├── ingest.py
│   │   │   ├── query.py
│   │   │   └── documents.py
│   │   ├── services/
│   │   │   ├── chunking.py
│   │   │   ├── embeddings.py
│   │   │   ├── vector_store.py      # FAISS wrapper
│   │   │   ├── retrieval.py
│   │   │   └── generation.py        # Groq client + prompt templates
│   │   ├── models/
│   │   │   ├── db.py                 # SQLAlchemy models
│   │   │   └── schemas.py            # Pydantic request/response schemas
│   │   ├── db/
│   │   │   └── session.py
│   │   └── utils/
│   │       └── logging.py
│   ├── data/
│   │   ├── faiss_index/
│   │   └── knowledgeforge.db         # SQLite file (gitignored)
│   ├── sample_kb/                    # sample knowledge base documents
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── main.js
│   │   ├── App.vue
│   │   ├── components/
│   │   │   ├── ChatWindow.vue
│   │   │   ├── MessageBubble.vue
│   │   │   ├── SourceCitation.vue
│   │   │   ├── KnowledgeBasePanel.vue
│   │   │   └── UploadDropzone.vue
│   │   ├── stores/
│   │   │   └── chatStore.js          # Pinia store
│   │   ├── api/
│   │   │   └── client.js             # axios instance + endpoints
│   │   └── assets/
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── docs/
│   ├── architecture-diagram.png
│   └── evaluation_sheet.md
├── README.md
├── AI_USAGE.md
└── .gitignore
```

## Module Responsibilities
- `routers/ingest.py`: validates file type/size, delegates to chunking + embedding + vector_store services.
- `routers/query.py`: orchestrates embed → retrieve → threshold → generate → persist.
- `routers/documents.py`: list/delete documents, trigger re-index.
- `services/chunking.py`: recursive character/token-based splitter (configurable size=500 tokens, overlap=50).
- `services/embeddings.py`: singleton MiniLM model loader + `embed(texts: list[str]) -> np.ndarray`.
- `services/vector_store.py`: FAISS `IndexFlatIP` wrapper with add/search/persist/load, id-mapping to SQLite chunk rows.
- `services/retrieval.py`: top-k search + similarity threshold logic.
- `services/generation.py`: Groq client, grounding-strict system prompt, source-formatting of the final answer.

## Database Design (SQLite via SQLAlchemy)
```
documents
  id            INTEGER PK
  filename      TEXT
  uploaded_at   DATETIME
  status        TEXT   -- 'processing' | 'ready' | 'error'
  num_chunks    INTEGER

chunks
  id            INTEGER PK
  document_id   INTEGER FK -> documents.id
  chunk_index   INTEGER
  text          TEXT
  page_number   INTEGER NULL
  faiss_vector_id INTEGER   -- maps to FAISS row index

chat_messages
  id            INTEGER PK
  session_id    TEXT
  role          TEXT    -- 'user' | 'assistant'
  content       TEXT
  sources_json  TEXT NULL   -- serialized list of {document, chunk_id, snippet}
  created_at    DATETIME
```

## API Design
- `POST /ingest` — multipart file upload → `{document_id, status}`
- `GET /documents` — list documents with status/chunk counts
- `DELETE /documents/{id}` — remove document, its chunks, and rebuild FAISS index
- `POST /query` — `{question, session_id}` → `{answer, sources: [{document, snippet, score}], grounded: bool}`
- `GET /chat/{session_id}` — retrieve chat history
- `GET /health` — liveness/readiness probe

All endpoints return typed Pydantic schemas; errors use a consistent `{detail, code}` envelope with appropriate HTTP status codes (400 validation, 404 not found, 422 unprocessable, 500 server error).

## Tech Stack
- **Backend**: FastAPI, Uvicorn, SQLAlchemy, Pydantic v2
- **Embeddings**: sentence-transformers (`all-MiniLM-L6-v2`), local CPU inference
- **Vector Store**: FAISS (`faiss-cpu`), `IndexFlatIP` with normalized vectors (cosine similarity)
- **LLM**: Groq API (e.g., `llama-3.1-8b-instant` or current recommended Groq model)
- **Database**: SQLite (dev + demo scale)
- **Frontend**: Vue 3 + Vite, Pinia (state), Axios (HTTP), Tailwind CSS (styling)
- **PDF parsing**: PyMuPDF (`fitz`)

## Deployment Architecture
Default recommendation (single provider, simplest for a student demo): **Render**.
- Backend: Render Web Service (Docker or native Python), persistent disk mounted for `data/faiss_index` and `knowledgeforge.db`.
- Frontend: Render Static Site (Vite build output), or alternatively Vercel/Netlify if a separate host is preferred — CORS configured on FastAPI to allow the frontend origin.
- Alternative: Railway or Fly.io for backend if Render free-tier disk persistence is insufficient.
- Environment variables (`GROQ_API_KEY`, `CORS_ORIGINS`, `DATABASE_URL`) set via the platform's secret manager — never committed.

## Testing Strategy
- **Unit tests** (backend): chunking boundary cases, embedding shape/consistency, FAISS add/search round-trip, threshold logic.
- **Integration tests**: `/ingest` → `/query` full round-trip against a fixture PDF, asserting a known chunk is retrieved and cited.
- **Fallback tests**: deliberately out-of-KB questions from the evaluation sheet must trigger the fallback path, not a hallucinated answer.
- **Frontend**: component tests for `MessageBubble` (renders sources correctly) and `UploadDropzone` (rejects unsupported types) using Vitest + Vue Test Utils.

## CI/CD
GitHub Actions workflow (`.github/workflows/ci.yml`):
- On PR/push to `main`: install backend deps, run `pytest`; install frontend deps, run `npm run lint` + `npm run test`; build frontend (`npm run build`) to catch build errors.
- Deployment remains manual/platform-triggered (Render auto-deploy on `main` push) — no auto-deploy from CI in this assignment's scope.

## Logging
Structured logging via Python `logging` module (JSON formatter in production, human-readable in dev). Log: ingestion events (doc id, chunk count, duration), query events (question hash, retrieved chunk ids, similarity scores, grounded/fallback decision, latency), and all errors with stack traces. No PII or raw API keys logged.

## Monitoring
- `/health` endpoint for uptime checks (Render's built-in health check).
- Basic request latency logging per endpoint (middleware timing).
- Manual review of the evaluation sheet results as the primary "quality monitoring" mechanism for this assignment (no external APM required at this scale).
