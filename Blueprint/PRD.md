# PRD.md — DocuMind-InnoViast

## Executive Summary
DocuMind is a Retrieval-Augmented Generation (RAG) knowledge assistant that answers user questions strictly from a curated set of uploaded or predefined documents. It combines a FastAPI backend (chunking, embeddings, retrieval, Groq-powered generation) with a Vue 3 (Vite) frontend chat interface, and enforces grounded, source-cited answers with an explicit fallback when the knowledge base doesn't contain the answer.

This is Week 4 of the INNOVIAST Track 03 (AI Chatbot Internship) internship — a "Strategic Redesign / Productization" assignment, meaning the bar is a polished, deployable, demo-ready product, not a proof of concept.

## Problem Statement
Generic LLM chatbots hallucinate facts and cannot be trusted to answer from a specific, bounded set of documents (policies, manuals, course material, internal docs). Users need a chatbot that:
- Only answers from a known knowledge base.
- Shows exactly which document/chunk an answer came from.
- Clearly says "I don't know" instead of inventing an answer when the knowledge base lacks the information.

## Vision
A small, trustworthy, self-hostable RAG assistant that any student, team, or small business could point at their own documents and deploy in an afternoon — with retrieval quality and grounding as the core differentiator, not UI flash.

## Goals
- Ingest PDFs/text documents into a searchable knowledge base.
- Chunk and embed documents locally (no paid embedding API required).
- Retrieve relevant chunks via FAISS similarity search.
- Generate grounded answers via Groq LLM, citing sources.
- Provide a clear, styled fallback when no relevant chunk is found.
- Ship as a working, deployed prototype with README, AI_USAGE.md, and demo media.

## Non-goals
- Multi-tenant SaaS with billing/auth (out of scope for this assignment).
- Real-time collaborative document editing.
- Support for non-text modalities (audio, video transcripts) in v1.
- Fine-tuning or training custom embedding/LLM models.
- Production-grade horizontal scaling (single-instance deployment is acceptable).

## Target Audience
- **Primary**: Students/small teams who want to query a fixed document set (e.g., course notes, policy docs, product manuals) without hallucination risk.
- **Secondary**: Evaluators/mentors reviewing the INNOVIAST Week 4 submission for functionality, UX, and grounding quality.

## User Personas
1. **Ayesha, University Student** — Uploads lecture PDFs before an exam, asks specific questions, needs page/section-level source references to verify answers against her notes.
2. **Mentor/Evaluator** — Tests the app with tricky questions (in-KB and deliberately out-of-KB) to check grounding discipline and fallback behavior.
3. **Small Business Owner** — Wants a quick internal FAQ bot over a handful of PDF policy documents, no technical setup beyond following the README.

## User Stories
- As a user, I can upload one or more documents (PDF/TXT/MD) to build a knowledge base.
- As a user, I can ask a natural-language question and receive an answer grounded in the documents.
- As a user, I can see which source document(s)/chunk(s) the answer was drawn from.
- As a user, when my question isn't answerable from the knowledge base, I get a clear, honest fallback message instead of a guess.
- As a user, I can see my conversation history within a session.
- As an evaluator, I can inspect a predefined sample knowledge base and a test-question evaluation sheet to verify grounding quality.

## Functional Requirements
- FR1: Document ingestion endpoint accepting PDF/TXT/MD uploads.
- FR2: Text extraction + chunking pipeline (configurable chunk size/overlap).
- FR3: Local embedding generation (sentence-transformers MiniLM) for each chunk.
- FR4: FAISS index build/update and persistence to disk.
- FR5: Similarity search retrieval (top-k configurable) given a query embedding.
- FR6: Groq LLM call with retrieved context injected into a grounding-strict system prompt.
- FR7: Response includes inline/appended source references (document name + chunk snippet).
- FR8: Confidence/relevance threshold — if top-k similarity scores fall below threshold, return fallback message instead of calling the LLM with weak context (or explicitly instruct the LLM to refuse).
- FR9: Chat UI with message history, loading states, and source display per message.
- FR10: Knowledge base management view (list ingested documents, re-index, delete).
- FR11: Persistence layer (SQLite) for document metadata and chat history.

## Non-functional Requirements
- NFR1: Answers must never fabricate facts not present in retrieved context (grounding discipline enforced via prompt + threshold).
- NFR2: p95 query response time under 6 seconds on free-tier Groq + local FAISS.
- NFR3: No API keys or secrets committed to git (`.env` + `.gitignore` enforced).
- NFR4: Backend and frontend independently runnable in local dev with a single documented command each.
- NFR5: Accessible UI (keyboard navigable chat input, sufficient color contrast, ARIA labels on interactive elements).
- NFR6: Graceful error handling for unsupported file types, empty knowledge base, and LLM/API failures.

## Core Features
- Document upload & ingestion pipeline
- Chunking + local embeddings + FAISS retrieval
- Groq-powered grounded chat with source citations
- Explicit "not found in knowledge base" fallback
- Chat history within session
- Knowledge base management panel

## Nice-to-have Features
- Highlighted matching text spans within source snippets
- Multi-document comparison answers ("what do documents A and B say differently about X?")
- Export chat transcript as Markdown/PDF
- Dark mode toggle

## Future Features
- Multi-user auth + per-user knowledge bases
- Cloud vector DB (Pinecone/Supabase pgvector) swap for scale
- Streaming token-by-token responses
- Feedback loop (thumbs up/down) to log retrieval quality over time

## Acceptance Criteria
- Uploading a sample PDF results in it appearing in the knowledge base list and being queryable within the same session.
- A question with a clear answer in the KB returns a correct, source-cited answer.
- A question with no relevant content in the KB returns the fallback message, not a fabricated answer, in at least 95% of the evaluation sheet's out-of-KB test cases.
- All source citations reference an actual ingested document and a real matching chunk (verifiable by evaluator).
- The app is reachable via a public live-preview URL with no crashes on the documented demo flow.

## Risks
- **Weak retrieval on small/ambiguous KBs** → Mitigate with tunable chunk size/overlap and a relevance-score threshold before generation.
- **Groq free-tier rate limits during demo** → Mitigate by caching recent responses and keeping demo KB small; document fallback behavior if rate-limited.
- **Local embedding model cold-start latency on first request** → Mitigate by warming the model at server startup.
- **Scope creep into multi-document reasoning** → Mitigate by explicitly deferring cross-document synthesis to "nice-to-have."

## Success Metrics
- Grounding accuracy on evaluation sheet ≥ 90% (correct answer or correct fallback).
- End-to-end demo (upload → query → cited answer → fallback case) completes without manual intervention.
- Meets all six INNOVIAST Week 4 evaluation weighting categories (Functionality 30%, UI/UX 20%, Code Structure 15%, GitHub Management 10%, Creativity 10%, Presentation 10%, Consistency 5%).

## Open Questions
- Should the evaluation-sheet fallback threshold be a fixed similarity cutoff or an LLM self-assessed "can I answer this?" step? (Recommendation in Architecture.md: hybrid — score threshold first, LLM instructed to refuse as a second safeguard.)
- Final deployment target (Render vs. Railway vs. Fly.io) — deferred; Architecture.md documents a Render-based default with alternatives noted.
