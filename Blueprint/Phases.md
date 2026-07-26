# Phases.md — Development Roadmap

## Phase 0 — Project Initialization
**Objective**: Establish repo skeleton, tooling, and empty-but-runnable backend/frontend.
**Deliverables**: GitHub repo `DocuMind-InnoViast` created; folder structure per Architecture.md; backend `main.py` returns `{"status": "ok"}` on `/health`; frontend Vite app boots to a blank page.
**Dependencies**: None.
**Tasks**:
- Init git repo, add `.gitignore` (Python, Node, `.env`, `data/`).
- Scaffold FastAPI app with `/health` route.
- Scaffold Vue 3 + Vite app with Tailwind configured.
- Add `requirements.txt` and `package.json` with pinned core deps.
- Add `.env.example` with `GROQ_API_KEY=`, `CORS_ORIGINS=`.
**Completion Criteria**: Both apps run locally (`uvicorn app.main:app --reload`, `npm run dev`); `/health` returns 200.
**Testing Requirements**: Smoke test hitting `/health`.
**Suggested Commit Name**: `chore: initialize project skeleton`

---

## Phase 1 — Environment & Config Setup
**Objective**: Centralize configuration and secrets handling.
**Deliverables**: `config.py` loading env vars via `pydantic-settings`; CORS middleware configured; Groq client wrapper instantiated (no calls yet).
**Dependencies**: Phase 0.
**Tasks**:
- Implement `Settings` class (Groq key, DB URL, CORS origins, chunk size/overlap, top_k, similarity threshold).
- Wire CORS middleware in `main.py` using settings.
- Add a `services/generation.py` stub that instantiates the Groq client from settings.
**Completion Criteria**: App fails fast with a clear error if `GROQ_API_KEY` missing; CORS allows frontend origin in dev.
**Testing Requirements**: Unit test that `Settings` raises on missing required var.
**Suggested Commit Name**: `feat(config): add centralized settings and CORS setup`

---

## Phase 2 — Database Layer
**Objective**: SQLite schema and SQLAlchemy models live and migratable.
**Deliverables**: `documents`, `chunks`, `chat_messages` tables; Alembic initialized with first migration.
**Dependencies**: Phase 1.
**Tasks**:
- Define SQLAlchemy models per Architecture.md schema.
- Set up Alembic, generate + apply initial migration.
- Add `db/session.py` with a FastAPI dependency for DB sessions.
**Completion Criteria**: Fresh clone → `alembic upgrade head` creates a working `knowledgeforge.db`.
**Testing Requirements**: Unit test creating/reading a `documents` row via the session dependency.
**Suggested Commit Name**: `feat(db): add SQLAlchemy models and Alembic migrations`

---

## Phase 3 — Ingestion Pipeline (Chunking + Embeddings + FAISS)
**Objective**: Upload a document and end up with searchable vectors.
**Deliverables**: `POST /ingest` fully functional; FAISS index persisted to disk; sample_kb documents ingested successfully.
**Dependencies**: Phase 2.
**Tasks**:
- Implement `chunking.py` (recursive splitter, configurable size/overlap).
- Implement `embeddings.py` (MiniLM singleton loader, batch `embed()`).
- Implement `vector_store.py` (FAISS `IndexFlatIP`, add/search/persist/load, id-mapping to `chunks.faiss_vector_id`).
- Implement `routers/ingest.py`: validate file → extract text (PyMuPDF for PDF) → chunk → embed → store chunks in SQLite → add vectors to FAISS → persist index.
- Add 3-5 sample knowledge base documents to `backend/sample_kb/`.
**Completion Criteria**: Uploading a sample PDF creates the expected number of `chunks` rows and grows the FAISS index accordingly.
**Testing Requirements**: Unit tests for chunking boundaries; integration test for full ingest round-trip on a fixture PDF.
**Suggested Commit Name**: `feat(ingestion): implement chunking, embedding, and FAISS indexing`

---

## Phase 4 — Retrieval & Grounded Generation
**Objective**: Answer questions grounded in retrieved chunks, with fallback.
**Deliverables**: `POST /query` fully functional with threshold-gated fallback and Groq-generated, source-cited answers.
**Dependencies**: Phase 3.
**Tasks**:
- Implement `retrieval.py`: embed query, FAISS top-k search, similarity threshold check.
- Implement `generation.py`: grounding-strict system prompt template (instructs the model to answer only from provided context and explicitly say "not found" if context is insufficient), Groq API call, response formatting with source snippets.
- Implement `routers/query.py`: orchestrate retrieval → (fallback | generation) → persist `chat_messages` row.
- Build the evaluation sheet: 10-15 questions (mix of clearly-in-KB and clearly-out-of-KB) with expected outcomes.
**Completion Criteria**: In-KB questions return correct, cited answers; out-of-KB questions reliably trigger fallback (target ≥90% on eval sheet).
**Testing Requirements**: Integration tests covering both grounded and fallback paths; run full evaluation sheet manually and log pass rate.
**Suggested Commit Name**: `feat(retrieval): implement grounded query pipeline with fallback`

---

## Phase 5 — Document Management Endpoints
**Objective**: Let users see and manage what's in the knowledge base.
**Deliverables**: `GET /documents`, `DELETE /documents/{id}` (with FAISS index rebuild), `GET /chat/{session_id}`.
**Dependencies**: Phase 4.
**Tasks**:
- Implement list/delete endpoints.
- Implement FAISS index rebuild-on-delete strategy (rebuild from remaining chunks, since `IndexFlatIP` doesn't support in-place row deletion).
- Implement chat history retrieval endpoint.
**Completion Criteria**: Deleting a document removes its chunks and its vectors are no longer retrievable.
**Testing Requirements**: Integration test: ingest → delete → query no longer returns deleted doc's content.
**Suggested Commit Name**: `feat(documents): add list, delete, and history endpoints`

---

## Phase 6 — Frontend Foundation
**Objective**: Vue app shell, routing-free single page, Pinia store, API client wired to backend.
**Deliverables**: `App.vue` layout, `chatStore.js`, `api/client.js` fully wired to all backend endpoints.
**Dependencies**: Phase 5 (backend endpoints available), can start in parallel from Phase 3 with mocked responses.
**Tasks**:
- Set up Axios instance with base URL from `.env`.
- Implement Pinia `chatStore` (messages, documents, loading, error state).
- Build layout shell (header, chat panel, KB sidebar) per Design.md.
**Completion Criteria**: Frontend can fetch `/documents` and render an (initially empty) list.
**Testing Requirements**: Vitest test for store actions (mocked API responses).
**Suggested Commit Name**: `feat(frontend): scaffold app shell, store, and API client`

---

## Phase 7 — Core Chat & Upload UI
**Objective**: Full user-facing feature completeness.
**Deliverables**: `UploadDropzone.vue`, `ChatWindow.vue`, `MessageBubble.vue`, `SourceCitation.vue`, `KnowledgeBasePanel.vue` fully functional and wired.
**Dependencies**: Phase 6.
**Tasks**:
- Upload flow with progress/loading and success/error states.
- Chat input + message list with auto-scroll.
- Source citation expandable panel per assistant message.
- Fallback message styled distinctly (e.g., muted/info style, not error-red).
**Completion Criteria**: Full user journey (upload → ask in-KB question → see cited answer → ask out-of-KB question → see fallback) works end-to-end locally.
**Testing Requirements**: Component tests for `MessageBubble` (source rendering) and `UploadDropzone` (file type rejection).
**Suggested Commit Name**: `feat(chat): implement upload, chat, and source citation UI`

---

## Phase 8 — Testing & Hardening
**Objective**: Raise confidence before deployment.
**Deliverables**: Backend + frontend test suites passing in CI; manual evaluation sheet run and results documented.
**Dependencies**: Phase 7.
**Tasks**:
- Fill out remaining unit/integration test gaps per Rules.md testing requirements.
- Run full evaluation sheet, record pass/fail per question in `docs/evaluation_sheet.md`.
- Fix any grounding failures (tune threshold, chunk size, or prompt).
- Add GitHub Actions CI workflow (lint + test + frontend build).
**Completion Criteria**: CI green on `main`; evaluation sheet pass rate ≥ 90%.
**Testing Requirements**: Full suite run locally and in CI.
**Suggested Commit Name**: `test: complete test coverage and CI pipeline`

---

## Phase 9 — Optimization
**Objective**: Polish performance and UX rough edges.
**Deliverables**: Warm-start embedding model at boot; response latency logged and acceptable (<6s p95 locally); UI loading/skeleton states polished.
**Dependencies**: Phase 8.
**Tasks**:
- Add startup event to pre-load MiniLM model.
- Add request-timing middleware and log slow queries.
- Polish empty states, error states, and mobile responsiveness per Design.md.
**Completion Criteria**: No visible layout breakage on mobile viewport; cold-start latency eliminated for first user query.
**Testing Requirements**: Manual responsive/device testing; latency spot-check logs reviewed.
**Suggested Commit Name**: `perf: warm model startup and polish UX states`

---

## Phase 10 — Deployment & Submission Package
**Objective**: Publicly deployed, fully documented, submission-ready.
**Deliverables**: Live backend + frontend URLs; README.md complete; AI_USAGE.md complete; demo recording + screenshots; evaluation sheet finalized.
**Dependencies**: Phase 9.
**Tasks**:
- Deploy backend to Render (or chosen alternative) with persistent disk for `data/`.
- Deploy frontend (Render Static Site / Vercel / Netlify), set `VITE_API_BASE_URL` to backend URL, configure CORS accordingly.
- Finalize README (overview, problem statement, features, tech stack, setup, screenshots, deployment link, learning outcomes).
- Finalize AI_USAGE.md.
- Record 1-2 min demo video; capture 3-5 screenshots.
- Tag release / final commit, verify clean git history.
**Completion Criteria**: Fresh visitor can open the live URL, upload a doc, and get a grounded + fallback answer with zero local setup.
**Testing Requirements**: Full manual smoke test against the live deployed URLs (not local).
**Suggested Commit Name**: `chore: finalize deployment and submission package`
