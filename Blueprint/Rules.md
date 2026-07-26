# Rules.md — DocuMind-InnoViast Engineering Rulebook

## Coding Standards
- Python: PEP 8, type hints on all function signatures, `black` + `ruff` for formatting/linting.
- JavaScript/Vue: ESLint (Vue 3 recommended config) + Prettier. `<script setup>` syntax for all components.
- DO write small, single-responsibility functions (<40 lines as a guideline).
- DON'T write functions that both fetch data and format it for display — separate concerns.

## Architecture Rules
- DO keep FastAPI routers thin — business logic lives in `services/`, not in route handlers.
- DO treat the FAISS index and SQLite as the only sources of truth; never cache retrieval results in a way that can drift from them.
- DON'T let the frontend talk directly to FAISS/SQLite — always through the FastAPI API layer.
- DON'T mix embedding-model logic into the generation service — keep `embeddings.py` and `generation.py` independent and swappable.

## Naming Conventions
- Python: `snake_case` for functions/variables, `PascalCase` for classes, `UPPER_SNAKE` for constants.
- Vue: `PascalCase` component filenames (`ChatWindow.vue`), `camelCase` for props/methods/composables.
- API routes: plural nouns, kebab-case where multi-word (`/documents`, `/chat-history`).
- DB tables: plural snake_case (`documents`, `chat_messages`).

## Folder Rules
- One responsibility per top-level backend folder (`routers/`, `services/`, `models/`, `db/`, `utils/`).
- No business logic in `main.py` beyond app/router wiring and middleware registration.
- Frontend: components stay presentation-focused; data-fetching logic lives in `api/client.js` and store actions, not inside `.vue` files.

## Component Rules
- Vue components must not directly call `axios`/`fetch` — always go through `api/client.js` via the Pinia store.
- Every component that renders a list must handle empty and loading states explicitly.
- Props must be typed (`defineProps` with types), no untyped `props: ['foo']`.

## State Rules
- All chat/session state lives in the single `chatStore` (Pinia) — no component-local duplication of shared state.
- Backend stays stateless between requests; nothing beyond the embedding-model singleton may live in process memory.

## API Rules
- All request/response bodies validated with Pydantic schemas — no raw `dict` payloads.
- Every endpoint documents its response model for OpenAPI/Swagger auto-docs.
- Consistent error envelope: `{"detail": str, "code": str}` with correct HTTP status codes.
- No endpoint should call Groq without first checking the retrieval similarity threshold.

## Database Rules
- All schema changes via Alembic migrations — no manual `ALTER TABLE`.
- Foreign keys enforced (`chunks.document_id → documents.id`, cascade delete).
- No raw SQL string interpolation — use SQLAlchemy ORM/Core parameterized queries only.

## Security Rules
- DO load `GROQ_API_KEY` and all secrets from environment variables via `.env` (never hardcoded).
- DO include `.env`, `data/*.db`, and `data/faiss_index/*` in `.gitignore`.
- DO validate uploaded file type and size server-side (not just via frontend `accept` attribute) — reject anything but PDF/TXT/MD, cap size (e.g., 20MB).
- DON'T log full document contents or API keys.
- DON'T trust `session_id` from the client for anything beyond history grouping — no privileged actions gated on it.

## Error Handling
- All service-layer functions raise typed exceptions (`IngestionError`, `RetrievalError`, `GenerationError`); routers catch and map to HTTP responses.
- Groq API failures (timeout, rate limit) must degrade to a user-facing "generation temporarily unavailable, please retry" message — never a raw stack trace to the client.
- Empty knowledge base on `/query` must return a clear "no documents ingested yet" response, not attempt retrieval.

## Validation
- File uploads: validate MIME type and extension both.
- Query text: reject empty/whitespace-only questions client- and server-side.
- Chunk size/overlap and top-k are config-driven (env or config.py), validated at startup with sane bounds.

## Logging
- Use structured logging (see Architecture.md); no `print()` statements in committed code.
- Log at INFO for lifecycle events (ingest complete, query answered), WARNING for fallback triggers, ERROR for exceptions.

## Testing
- Every new service function ships with at least one unit test.
- No PR merges to `main` without CI (lint + tests) passing.
- Fallback-path behavior is a required test case, not optional.

## Performance
- Batch-embed chunks during ingestion (single `model.encode(list)` call, not per-chunk loop).
- Reuse a single loaded embedding model instance across requests (startup singleton), never reload per request.
- FAISS index loaded into memory once at startup; persisted to disk after each ingest/delete.

## Accessibility
- All interactive elements keyboard-navigable and screen-reader labeled (`aria-label` on icon-only buttons).
- Color contrast ratio ≥ 4.5:1 for body text (WCAG AA).
- Loading and error states announced via `aria-live` regions in the chat window.

## Documentation
- Every public function/service has a docstring (Python) or JSDoc-style comment (JS) describing purpose, params, return.
- README.md kept current with setup steps that actually work from a clean clone (verify before submission).
- AI_USAGE.md honestly documents which parts used AI assistance and what was manually understood/verified, per the internship's Working Rules.

## Git Workflow
- Branch per feature/phase: `feature/ingestion-pipeline`, `feature/chat-ui`, etc.
- No direct commits to `main` for non-trivial changes — use PRs even solo, for a clean, reviewable history.
- Rebase or squash noisy WIP commits before merging.

## Commit Message Standards
- Conventional Commits format: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`.
- Example: `feat(retrieval): add similarity threshold fallback check`.

## Dependency Rules
- Preferred: FastAPI, SQLAlchemy, Pydantic, sentence-transformers, faiss-cpu, Groq SDK, Vue 3, Pinia, Axios, Tailwind CSS.
- Prohibited: no heavyweight orchestration frameworks (LangChain/LlamaIndex) unless explicitly revisited — this project implements retrieval directly for transparency and to avoid unnecessary abstraction at this scale.
- Any new dependency must be justified in a PR description (why it's needed, what it replaces).
- Pin versions in `requirements.txt` / `package.json` — no unpinned `latest`.
