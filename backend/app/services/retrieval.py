"""
DocuMind — Retrieval Service

Embeds user query, queries FAISS vector store, evaluates top similarity score against
SIMILARITY_THRESHOLD, and joins vector search results with SQLite chunk and document metadata.
"""

import logging
from typing import Dict, List, Tuple

from sqlalchemy.orm import Session

from app.config import settings
from app.models.db import ChunkModel, DocumentModel
from app.services.embeddings import embed
from app.services.vector_store import get_vector_store

logger = logging.getLogger(__name__)


def retrieve_context(
    query: str,
    db: Session,
    top_k: int | None = None,
    threshold: float | None = None,
) -> Tuple[List[Dict], bool]:
    """Retrieve top-k relevant context chunks for a query and check similarity threshold.

    Args:
        query: User natural language question.
        db: SQLAlchemy database session.
        top_k: Maximum number of chunks to retrieve (default from settings).
        threshold: Minimum similarity score required (default from settings).

    Returns:
        Tuple of ``(matched_chunks, is_grounded)``:
        - ``matched_chunks``: List of dicts containing chunk text, page, document info, score.
        - ``is_grounded``: ``True`` if top match score >= threshold; ``False`` if fallback triggered.
    """
    top_k = settings.TOP_K if top_k is None else top_k
    threshold = settings.SIMILARITY_THRESHOLD if threshold is None else threshold

    if not query or not query.strip():
        return [], False

    # 1. Embed query vector
    query_vector = embed([query.strip()])  # shape (1, 384)

    # 2. Search FAISS vector store
    store = get_vector_store()
    if store.total_vectors == 0:
        logger.info("Retrieval: Knowledge base is empty.")
        return [], False

    raw_results: List[Tuple[int, float]] = store.search(query_vector, top_k=top_k)
    if not raw_results:
        logger.info("Retrieval: No vector matches found for query '%s'", query)
        return [], False

    # 3. Check similarity threshold against top-1 result
    top_score = raw_results[0][1]
    is_grounded = top_score >= threshold

    logger.info(
        "Retrieval query='%s': top_score=%.4f (threshold=%.4f, grounded=%s)",
        query, top_score, threshold, is_grounded,
    )

    if not is_grounded:
        # Top match is too weak — return empty or low-relevance results marked as ungrounded
        return [], False

    # 4. Filter vector results above threshold and lookup SQLite metadata
    faiss_ids = [faiss_id for faiss_id, score in raw_results if score >= threshold]
    score_map = {faiss_id: score for faiss_id, score in raw_results if score >= threshold}

    # Query ChunkModel joined with DocumentModel from SQLite
    chunks = (
        db.query(ChunkModel)
        .join(DocumentModel, ChunkModel.document_id == DocumentModel.id)
        .filter(ChunkModel.faiss_vector_id.in_(faiss_ids))
        .all()
    )

    # Build rich citation objects
    context_chunks = []
    for chunk in chunks:
        score = score_map.get(chunk.faiss_vector_id, 0.0)
        context_chunks.append({
            "chunk_id": chunk.id,
            "document_id": chunk.document_id,
            "filename": chunk.document.filename,
            "chunk_index": chunk.chunk_index,
            "snippet": chunk.text,
            "page_number": chunk.page_number,
            "similarity_score": round(score, 4),
        })

    # Sort results by similarity score descending (matching FAISS ranking)
    context_chunks.sort(key=lambda x: x["similarity_score"], reverse=True)

    return context_chunks, True
