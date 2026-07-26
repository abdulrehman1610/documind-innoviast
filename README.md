# DocuMind — Grounded RAG Knowledge Assistant

DocuMind is a Retrieval-Augmented Generation (RAG) knowledge assistant that answers user questions grounded strictly in a set of uploaded PDF, TXT, or Markdown documents, with fallback behavior when the answer is not present. Built with a fast **FastAPI backend** and a premium, dark-themed **Vue 3 + Vite frontend**.

## Visual Design & Aesthetics

The interface is inspired by a modern, dark AI command-center workspace:
- **Collapsible Sidebar Layout**: Swaps between an expanded metadata-rich list (`260px`) and a compact icon-only rail (`72px`) for optimal focus.
- **Centred Gradient Orb Indicator**: Interactive rotating orb that spins slowly at rest and accelerates to pulse when "thinking".
- **Glassmorphic Input Pill**: Fully rounded (`9999px`) input bar with integrated inline actions.
- **Semantic Accents**: Grounded answers have a green border margin (`#3FCF8E`), while fallback "not-found" answers show with a warm amber accent (`#F0A857`).
- **Citation Exploration Drawer**: Slide-out detailed drawer displaying snippet source, similarity score, chunk index, and page number in monospaced formatting.

---

## Technical Stack & Architecture

### Backend (FastAPI + SQLite + FAISS)
- **Recursive Chunking Service**: Split text using a hierarchy of breaks (paragraphs → sentences → spaces) without relying on LangChain.
- **Sentence-Transformers Singleton**: Locally runs CPU embeddings (`all-MiniLM-L6-v2`) generating 384-dimensional normalized vectors.
- **FAISS (Inner Product)**: Nearest-neighbor search maps cosine similarity directly. It persists index updates to disk and fully rebuilds and realigns indexes during document deletion.
- **Grounded Answer Engine**: Orchestrates query embedding → vector query → 0.35 similarity threshold gate → Groq API generation (`Llama 3.1 8B Instant`).
- **Timing Logging Middleware**: Logs execution speed for each request, catching and warning on queries taking over 2 seconds.

### Frontend (Vue 3 + Tailwind + Pinia + Axios)
- **Centralized API Client**: Axios helper wrapper containing route handles.
- **Reactive Pinia Store**: Single-source-of-truth state management for chats, ingestion pipelines, session histories, and drawer highlights.

---

## Project Structure

```text
DocuMind-InnoViast/
├── Blueprint/                # Architecture specifications & roadmap
│   ├── Architecture.md
│   ├── Design.md
│   ├── Phases.md
│   ├── PRD.md
│   └── Rules.md
├── backend/                  # FastAPI Application
│   ├── app/
│   │   ├── db/              # SQLite connection config
│   │   ├── models/          # SQLAlchemy & Pydantic models
│   │   ├── routers/         # API endpoint routers (/ingest, /query, /documents)
│   │   ├── services/        # Logic (chunking, embeddings, FAISS, Groq)
│   │   ├── config.py        # Centralized settings schema
│   │   └── main.py          # Entrypoint & timing middlewares
│   ├── sample_kb/            # Mock documents for validation
│   └── tests/                # Pytest unit and integration tests
└── frontend/                 # Vue 3 SPA
    ├── src/
    │   ├── api/             # Axios API client
    │   ├── components/      # UI components (ChatWindow, KBPanel, Citation Drawer)
    │   ├── stores/          # Pinia chatStore state
    │   ├── App.vue          # Main layout container shell
    │   └── main.js          # App mounting
    └── package.json          # Vite configurations
```

---

## Local Setup & Installation

### Prerequisite
Ensure you have **Python 3.10+** and **Node.js 18+** installed. You will need a **Groq API Key** (get one free at [console.groq.com](https://console.groq.com/)).

### 1. Setup Backend
```powershell
cd backend

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment configuration file
copy .env.example .env
```
Open `.env` and fill in your `GROQ_API_KEY`:
```env
GROQ_API_KEY=your_groq_api_key_here
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
DATABASE_URL=sqlite:///./data/documind.db
FAISS_INDEX_PATH=./data/faiss_index
```

Start the backend server:
```powershell
uvicorn app.main:app --reload
```
The server will warm up the embedding model (first-time boot takes ~15-30s to download MiniLM) and run on `http://127.0.0.1:8000`. Swagger API documentation is available at `http://127.0.0.1:8000/docs`.

### 2. Setup Frontend
Open a new terminal shell:
```powershell
cd frontend

# Install packages
npm install

# Run hot-reloading dev server
npm run dev
```
The web app will run locally on `http://localhost:5173`.

---

## Running the Verification Tests

### Backend Unit & Integration Tests (Pytest)
From the `backend/` directory:
```powershell
# Run full suite (24 tests: chunking, DB cascade, vector routing, query matching)
pytest -v
```

### Frontend Store Unit Tests (Vitest)
From the `frontend/` directory:
```powershell
# Run vitest specs in headless mode
npm run test
```
