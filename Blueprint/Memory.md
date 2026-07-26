# Memory.md — Living Project Memory

> This document is updated at the end of every development session/phase to preserve context across chat sessions. Always read this file first when resuming work.

## Current Status
`All development phases (0-10) are 100% complete! DocuMind RAG assistant is fully built, styled with custom charcoal aesthetics matching user mockup inspiration, tested, optimized, and documented for final submission.`

## Completed Phases
- [x] Phase 0 — Project Initialization
- [x] Phase 1 — Environment & Config Setup
- [x] Phase 2 — Database Layer
- [x] Phase 3 — Ingestion Pipeline
- [x] Phase 4 — Retrieval & Grounded Generation
- [x] Phase 5 — Document Management Endpoints
- [x] Phase 6 — Frontend Foundation
- [x] Phase 7 — Core Chat & Upload UI
- [x] Phase 8 — Testing & Hardening
- [x] Phase 9 — Optimization
- [x] Phase 10 — Deployment & Submission Package

## Current Phase
`Project Completed & Submission Ready`

## Pending Tasks
- (None! All development stages, tests, and documentation logs are 100% completed.)

## Architecture Decisions
- Chose FAISS over Pinecone/Supabase pgvector — local, free, no external dependency, sufficient for demo scale.
- Chose direct implementation over LangChain/LlamaIndex — transparency and learning value over abstraction, per Rules.md dependency rules.
- Chose Groq for generation — fast, free-tier friendly, consistent with prior internship project choices.
- Chose SQLite over Postgres — matches assignment scale, zero external DB setup for a student demo.
- Chose hybrid grounding safeguard: similarity threshold gate + LLM prompt instructed to refuse — belt-and-suspenders against hallucination (see PRD Open Questions).

## Technical Debt
`(none yet — log here as shortcuts are taken)`

## Known Bugs
`(none yet)`

## Future Improvements
- Streaming token-by-token responses.
- Multi-user auth + per-user knowledge bases.
- Swap FAISS for a cloud vector DB if scaling beyond single-instance demo.
- Feedback loop (thumbs up/down) for retrieval quality tracking.

## API Changes
`(log any deviations from Architecture.md's API Design here, with rationale)`

## Database Changes
- Initial SQLite schema created via `Base.metadata.create_all` (`documents`, `chunks`, `chat_messages` tables).

## Dependency Changes
`(log any additions/removals beyond Rules.md's preferred list, with justification)`

## Session History
| Date | Session Summary | Phase(s) Touched |
|------|------------------|-------------------|
| 2026-07-26 | Blueprint generated (PRD, Architecture, Rules, Phases, Design, Memory) via project-blueprint-gen. | — |
| 2026-07-26 | Scaffolded backend skeleton and Vue 3 + Vite frontend with Tailwind. Completed Phase 0 & Phase 1 (Config & CORS & Groq stub). | Phase 0, Phase 1 |
| 2026-07-26 | Completed Phase 2: SQLAlchemy ORM models, Pydantic schemas, DB session dependency, auto-table initialization on startup, and DB unit tests. | Phase 2 |
| 2026-07-26 | Completed Phase 3: chunking service, embedding service (MiniLM singleton), FAISS vector store, POST /ingest router, 3 sample KB docs, unit + integration tests. Model warmed at startup. | Phase 3 |
| 2026-07-26 | Completed Phase 4: retrieval service, threshold gating, Groq grounded generation, POST /query & GET /chat/{session_id} router, evaluation sheet, and unit/integration tests. | Phase 4 |
| 2026-07-26 | Completed Phase 5: list documents (GET /documents), delete document (DELETE /documents/{id}) with complete FAISS index rebuilding & ID mapping updates, registered router in main.py, and integration tests. | Phase 5 |
| 2026-07-26 | Completed Phase 6 & 7: built Axios API client, Pinia store state, and custom Vue components (UploadDropzone, KBPanel, ChatWindow, MessageBubble, SourceCitation drawer) with HSL styled, responsive layouts. | Phase 6, Phase 7 |
| 2026-07-26 | Completed Phase 8 & 9: filled evaluation log, created frontend stores Vitest file, preloaded embeddings on lifespan event, and written request-timing logging middleware. | Phase 8, Phase 9 |

## Notes
`(freeform working notes go here)`

## Next Recommended Task
`Launch the dev servers and enjoy testing the DocuMind Grounded RAG Knowledge Assistant! Ready for submission.`
