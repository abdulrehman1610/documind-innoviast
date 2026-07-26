"""
DocuMind — FAISS Vector Store Service

Wrapper around faiss-cpu ``IndexFlatIP`` providing add / search / persist / load
operations, with id-mapping back to SQLite ``chunks.faiss_vector_id``.
"""

import logging
from pathlib import Path
from typing import List, Tuple

import faiss
import numpy as np

from app.config import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# File paths for persistence
# ---------------------------------------------------------------------------
INDEX_DIR: Path = settings.FAISS_INDEX_PATH
INDEX_FILE: Path = INDEX_DIR / "index.faiss"


class VectorStore:
    """FAISS ``IndexFlatIP`` wrapper with disk persistence.

    Uses inner-product search on L2-normalized vectors → cosine similarity.
    """

    def __init__(self, dimension: int | None = None) -> None:
        """Initialize or load an existing FAISS index.

        Args:
            dimension: Embedding vector dimension.  Required if creating a new
                index; ignored when loading from disk.
        """
        INDEX_DIR.mkdir(parents=True, exist_ok=True)

        if INDEX_FILE.exists():
            logger.info("Loading existing FAISS index from %s", INDEX_FILE)
            self.index: faiss.IndexFlatIP = faiss.read_index(str(INDEX_FILE))
            logger.info("FAISS index loaded — %d vectors.", self.index.ntotal)
        else:
            if dimension is None:
                # Auto-detect from embedding model
                from app.services.embeddings import get_embedding_dimension
                dimension = get_embedding_dimension()
                logger.info("Auto-detected embedding dimension: %d", dimension)
            logger.info("Creating new FAISS IndexFlatIP (dim=%d)", dimension)
            self.index = faiss.IndexFlatIP(dimension)

    # ------------------------------------------------------------------
    # Core operations
    # ------------------------------------------------------------------

    def add(self, vectors: np.ndarray) -> int:
        """Add vectors to the index and persist to disk.

        Args:
            vectors: ``(n, dim)`` float32 array of L2-normalized embeddings.

        Returns:
            int: Starting FAISS row id for the newly added vectors.
                 The ids are ``[start_id, start_id + n)``.
        """
        if vectors.ndim != 2:
            raise ValueError(f"Expected 2-D array, got shape {vectors.shape}")

        start_id = self.index.ntotal
        self.index.add(vectors.astype(np.float32))
        self._persist()
        logger.info(
            "Added %d vectors (ids %d–%d). Total: %d",
            len(vectors), start_id, start_id + len(vectors) - 1, self.index.ntotal,
        )
        return start_id

    def search(self, query_vector: np.ndarray, top_k: int | None = None) -> List[Tuple[int, float]]:
        """Find the top-k most similar vectors to the query.

        Args:
            query_vector: ``(1, dim)`` or ``(dim,)`` float32 query embedding.
            top_k: Number of results to return (default from settings).

        Returns:
            List of ``(faiss_vector_id, similarity_score)`` tuples, sorted
            descending by score.
        """
        top_k = top_k or settings.TOP_K

        if self.index.ntotal == 0:
            return []

        # Ensure correct shape
        if query_vector.ndim == 1:
            query_vector = query_vector.reshape(1, -1)

        # Clamp top_k to the actual index size
        effective_k = min(top_k, self.index.ntotal)

        scores, ids = self.index.search(query_vector.astype(np.float32), effective_k)

        results: List[Tuple[int, float]] = []
        for idx, score in zip(ids[0], scores[0]):
            if idx != -1:  # FAISS returns -1 for empty slots
                results.append((int(idx), float(score)))

        return results

    def rebuild(self, all_vectors: np.ndarray) -> None:
        """Rebuild the index from scratch (used after document deletion).

        ``IndexFlatIP`` does not support in-place row removal, so we rebuild
        from the full remaining vector set and persist.

        Args:
            all_vectors: ``(n, dim)`` float32 array of all remaining vectors.
        """
        dim = self.index.d
        self.index = faiss.IndexFlatIP(dim)
        if len(all_vectors) > 0:
            self.index.add(all_vectors.astype(np.float32))
        self._persist()
        logger.info("Rebuilt FAISS index with %d vectors.", self.index.ntotal)

    @property
    def total_vectors(self) -> int:
        """Return the current number of vectors in the index."""
        return self.index.ntotal

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _persist(self) -> None:
        """Write the current index to disk."""
        faiss.write_index(self.index, str(INDEX_FILE))
        logger.debug("FAISS index persisted to %s", INDEX_FILE)


# ---------------------------------------------------------------------------
# Module-level singleton (lazy — created on first use)
# ---------------------------------------------------------------------------
_store: VectorStore | None = None


def get_vector_store(dimension: int | None = None) -> VectorStore:
    """Return the singleton VectorStore instance.

    Args:
        dimension: Required on first call if no index exists on disk.

    Returns:
        VectorStore: The singleton instance.
    """
    global _store
    if _store is None:
        _store = VectorStore(dimension=dimension)
    return _store


def reset_vector_store(clear_disk: bool = False) -> None:
    """Reset the singleton (used in testing or after full index rebuild).

    Args:
        clear_disk: If True, deletes the index.faiss file on disk.
    """
    global _store
    if clear_disk and INDEX_FILE.exists():
        try:
            INDEX_FILE.unlink()
        except Exception as e:
            logger.warning("Could not delete index file on reset: %s", e)
    _store = None
