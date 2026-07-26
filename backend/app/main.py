"""
DocuMind — FastAPI Backend Entrypoint

RAG knowledge assistant API providing document ingestion,
retrieval, and grounded generation endpoints.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="DocuMind API",
    description="Retrieval-Augmented Generation knowledge assistant API",
    version="0.1.0",
)

# ---------------------------------------------------------------------------
# CORS — permissive in dev; tightened via CORS_ORIGINS env var in production
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Phase 1 will load from config.py / env
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Health / readiness probe
# ---------------------------------------------------------------------------
@app.get("/health", tags=["system"])
async def health_check() -> dict:
    """Liveness / readiness probe.

    Returns:
        dict: ``{"status": "ok"}``
    """
    return {"status": "ok"}
