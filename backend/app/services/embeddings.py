"""
DocuMind — Embedding Service

Singleton loader for the sentence-transformers model with batch encoding.
Model is loaded once at import/startup and reused across all requests (Rules.md: Performance).
"""

import logging
from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer

from app.config import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Singleton model instance — loaded once, reused per-process (Rules.md)
# ---------------------------------------------------------------------------
_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    """Lazily load and cache the embedding model singleton.

    Returns:
        SentenceTransformer: Loaded model instance.
    """
    global _model
    if _model is None:
        model_name = settings.EMBEDDING_MODEL_NAME
        logger.info("Loading embedding model: %s ...", model_name)
        _model = SentenceTransformer(model_name)
        logger.info("Embedding model loaded successfully (dim=%d).", _model.get_sentence_embedding_dimension())
    return _model


def warm_model() -> None:
    """Pre-load the embedding model at startup to eliminate cold-start latency.

    Called from the FastAPI lifespan handler.
    """
    _get_model()
    logger.info("Embedding model warmed up.")


def embed(texts: List[str]) -> np.ndarray:
    """Encode a batch of texts into normalized embedding vectors.

    Uses a single ``model.encode()`` call for efficiency (Rules.md: batch-embed).
    Vectors are L2-normalized so that inner-product (IP) ≈ cosine similarity,
    which is what FAISS ``IndexFlatIP`` uses.

    Args:
        texts: List of text strings to embed.

    Returns:
        np.ndarray of shape ``(len(texts), embedding_dim)`` with float32 dtype,
        L2-normalized.
    """
    if not texts:
        return np.empty((0, _get_model().get_sentence_embedding_dimension()), dtype=np.float32)

    model = _get_model()
    embeddings = model.encode(
        texts,
        batch_size=64,
        show_progress_bar=False,
        normalize_embeddings=True,  # L2 normalize for cosine similarity via IP
        convert_to_numpy=True,
    )
    return embeddings.astype(np.float32)


def get_embedding_dimension() -> int:
    """Return the dimensionality of the current embedding model.

    Returns:
        int: Embedding vector dimension (e.g. 384 for MiniLM).
    """
    return _get_model().get_sentence_embedding_dimension()
