# Memory.md — Living Project Memory

> This document is updated at the end of every development session/phase to preserve context across chat sessions. Always read this file first when resuming work.

## Current Status
`Not started — blueprint approved, ready for Phase 0.`

## Completed Phases
- [ ] Phase 0 — Project Initialization
- [ ] Phase 1 — Environment & Config Setup
- [ ] Phase 2 — Database Layer
- [ ] Phase 3 — Ingestion Pipeline
- [ ] Phase 4 — Retrieval & Grounded Generation
- [ ] Phase 5 — Document Management Endpoints
- [ ] Phase 6 — Frontend Foundation
- [ ] Phase 7 — Core Chat & Upload UI
- [ ] Phase 8 — Testing & Hardening
- [ ] Phase 9 — Optimization
- [ ] Phase 10 — Deployment & Submission Package

## Current Phase
`Phase 0 — Project Initialization (not yet started)`

## Pending Tasks
`(populate as work begins)`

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
`(log any schema migrations beyond the initial Alembic migration here)`

## Dependency Changes
`(log any additions/removals beyond Rules.md's preferred list, with justification)`

## Session History
| Date | Session Summary | Phase(s) Touched |
|------|------------------|-------------------|
| 2026-07-26 | Blueprint generated (PRD, Architecture, Rules, Phases, Design, Memory) via project-blueprint-gen. No code written yet. | — |

## Notes
`(freeform working notes go here)`

## Next Recommended Task
`Begin Phase 0 — Project Initialization: scaffold backend/frontend skeletons and confirm both run locally before any feature code.`
