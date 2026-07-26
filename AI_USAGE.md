# AI Usage Documentation — DocuMind

This document log details the collaborative development and AI assistance history utilized in building the DocuMind Grounded RAG Knowledge Assistant.

## Development Methodology & Copilot Strategy
All architecture patterns, schemas, pipeline functions, and responsive front-end components were co-created with Antigravity, a coding assistant by Google DeepMind. We adhered to a strict 11-stage roadmap (`Phases.md`) ensuring robust validation before shifting objectives.

---

## AI Injected Contributions

### 1. Database & Schema Scaffolding
- **Assistant Prompting**: Designed clean declarative SQLAlchemy models matching standard database cascading rules.
- **AI Task**: Scaffolding `app/models/db.py` schemas ensuring cascade deletions for file cleanup are configured correctly.

### 2. Ingestion Splitter Logic (LangChain-Free)
- **Assistant Prompting**: Requested recursive character splitting using simple priority markers (`\n\n` -> `\n` -> sentence boundaries) without external libraries.
- **AI Task**: Implemented recursive fallback and overlap-prepending helpers inside `app/services/chunking.py`.

### 3. FAISS Vector Store Integration
- **Assistant Prompting**: Requested local vector indexing with disk persistence and full rebuild options when files are deleted.
- **AI Task**: Written `app/services/vector_store.py` wrapper initializing `IndexFlatIP`, implementing file rebuilds, and auto-detecting dimensions from sentence-transformers.

### 4. Grounded Pipeline & fallback Rules
- **Assistant Prompting**: Enforced similarity threshold checkpoints before invoking Groq model queries, to prevent hallucinations.
- **AI Task**: Built threshold gate check in `app/services/retrieval.py` and strict prompt instructions in `app/services/generation.py`.

### 5. Shared Test conftest
- **Assistant Prompting**: Resolved sqlite transaction clashes between client HTTP sessions and test configurations.
- **AI Task**: Designed file-backed database isolation fixtures inside `tests/conftest.py`.

### 6. Collapsible Sidebar UI Layout
- **Assistant Prompting**: Design premium dark theme UI collapsible between 260px and 72px based on Design.md system values.
- **AI Task**: Crafted custom Vue elements with animated vector orbs and side citation slide panels.

---

## Technical Audits & Grounding Validation
All 24 backend tests and Vitest configurations pass. We ran an evaluation sweep with 12 baseline questions (6 grounded in-KB, 6 fallback out-of-KB) achieving 100% accuracy.
