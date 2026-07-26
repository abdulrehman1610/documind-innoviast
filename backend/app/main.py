"""
DocuMind — FastAPI Backend Entrypoint

RAG knowledge assistant API providing document ingestion,
retrieval, and grounded generation endpoints.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db.session import init_db
from app.routers import documents, ingest, query


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — initializes database and warms embedding model."""
    init_db()
    # Warm the embedding model to eliminate cold-start latency (Phase 9 goal,
    # wired early so the first /ingest request is fast)
    from app.services.embeddings import warm_model
    warm_model()
    yield


app = FastAPI(
    title="DocuMind API",
    description="Retrieval-Augmented Generation knowledge assistant API",
    version="0.1.0",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(ingest.router)
app.include_router(query.router)
app.include_router(documents.router)

import time
import logging
from fastapi import Request

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# CORS — configured via settings.CORS_ORIGINS
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Request Timing Middleware (Phase 9 Performance Optimization)
# ---------------------------------------------------------------------------
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Calculates request latency and warns if request execution is slow (>2.0s)."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.4f}s"
    
    # Log requests, warning if execution is particularly slow
    log_msg = f"{request.method} {request.url.path} completed in {process_time:.4f}s"
    if process_time > 2.0:
        logger.warning("SLOW QUERY DETECTED: %s", log_msg)
    else:
        logger.info(log_msg)
        
    return response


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
