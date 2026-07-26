# DocuMind-InnoViast

A Retrieval-Augmented Generation (RAG) knowledge assistant that answers user questions strictly from uploaded documents — with source citations and honest "I don't know" fallbacks.

> **INNOVIAST Track 03 — AI Chatbot Internship, Week 4**

## Features

- 📄 Upload PDF/TXT/MD documents to build a searchable knowledge base
- 🔍 Semantic similarity search via FAISS + sentence-transformers
- 🤖 Grounded answers from Groq LLM with inline source citations
- 🚫 Explicit fallback when the knowledge base lacks the answer
- 💬 Session-based chat history
- 📚 Knowledge base management (list, delete, re-index)

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI, SQLAlchemy, Pydantic v2 |
| Embeddings | sentence-transformers (`all-MiniLM-L6-v2`), local CPU |
| Vector Store | FAISS (`faiss-cpu`) |
| LLM | Groq API |
| Database | SQLite |
| Frontend | Vue 3 + Vite, Pinia, Axios, Tailwind CSS |
| PDF Parsing | PyMuPDF |

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- A [Groq API key](https://console.groq.com/)

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
cp .env.example .env          # then fill in your GROQ_API_KEY
uvicorn app.main:app --reload
```
Backend runs at `http://localhost:8000`. Verify: `GET /health` → `{"status": "ok"}`.

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173`.

## Project Structure
```
DocuMind-InnoViast/
├── backend/           # FastAPI API server
│   ├── app/           # Application code
│   ├── data/          # SQLite DB + FAISS index (gitignored)
│   ├── sample_kb/     # Sample knowledge base documents
│   └── tests/         # Backend test suite
├── frontend/          # Vue 3 + Vite SPA
├── Blueprint/         # PRD, Architecture, Design, Phases, Rules
└── docs/              # Architecture diagram, evaluation sheet
```

## License
This project is part of the INNOVIAST internship program.
