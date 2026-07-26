"""
DocuMind — Text Chunking Service

Recursive character-based text splitter with configurable chunk size and overlap.
No external dependencies (LangChain-free, per Rules.md).
"""

import logging
from typing import List

from app.config import settings

logger = logging.getLogger(__name__)


def chunk_text(
    text: str,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> List[str]:
    """Split text into overlapping chunks of approximately ``chunk_size`` characters.

    Uses a hierarchy of separators (double newline → single newline → sentence
    endings → spaces) to find natural break points, falling back to hard character
    splits only when no separator is found within the window.

    Args:
        text: Raw document text to split.
        chunk_size: Max characters per chunk (default from settings).
        chunk_overlap: Overlap between consecutive chunks (default from settings).

    Returns:
        List of non-empty text chunks.
    """
    chunk_size = settings.CHUNK_SIZE if chunk_size is None else chunk_size
    chunk_overlap = settings.CHUNK_OVERLAP if chunk_overlap is None else chunk_overlap

    if not text or not text.strip():
        return []

    # Clean up excessive whitespace but preserve paragraph structure
    text = text.strip()

    separators = ["\n\n", "\n", ". ", "! ", "? ", "; ", ", ", " "]
    chunks = _recursive_split(text, separators, chunk_size)

    # Apply overlap by extending each chunk with trailing text from previous
    if chunk_overlap > 0 and len(chunks) > 1:
        chunks = _apply_overlap(chunks, chunk_overlap)

    # Filter out empty / whitespace-only chunks
    chunks = [c.strip() for c in chunks if c.strip()]

    logger.info("Chunked text into %d chunks (size=%d, overlap=%d)", len(chunks), chunk_size, chunk_overlap)
    return chunks


def _recursive_split(
    text: str,
    separators: List[str],
    chunk_size: int,
) -> List[str]:
    """Recursively split text using a hierarchy of separators.

    Args:
        text: Text to split.
        separators: Ordered list of separators to try (broadest first).
        chunk_size: Maximum chunk length in characters.

    Returns:
        List of text chunks.
    """
    # Base case: text fits in one chunk
    if len(text) <= chunk_size:
        return [text] if text.strip() else []

    # Try each separator in order of preference
    for sep in separators:
        if sep in text:
            parts = text.split(sep)
            chunks: List[str] = []
            current = ""

            for part in parts:
                candidate = current + sep + part if current else part

                if len(candidate) <= chunk_size:
                    current = candidate
                else:
                    if current:
                        chunks.append(current)
                    # If this single part exceeds chunk_size, recurse with
                    # finer separators
                    if len(part) > chunk_size:
                        remaining_seps = separators[separators.index(sep) + 1:]
                        if remaining_seps:
                            chunks.extend(
                                _recursive_split(part, remaining_seps, chunk_size)
                            )
                        else:
                            # Last resort: hard character split
                            chunks.extend(_hard_split(part, chunk_size))
                        current = ""
                    else:
                        current = part

            if current:
                chunks.append(current)

            return chunks

    # No separator found — hard split
    return _hard_split(text, chunk_size)


def _hard_split(text: str, chunk_size: int) -> List[str]:
    """Split text into fixed-size character chunks (last resort).

    Args:
        text: Text to split.
        chunk_size: Maximum chunk length.

    Returns:
        List of text chunks.
    """
    return [text[i: i + chunk_size] for i in range(0, len(text), chunk_size)]


def _apply_overlap(chunks: List[str], overlap: int) -> List[str]:
    """Prepend trailing characters from the previous chunk to create overlap.

    Args:
        chunks: Ordered list of text chunks.
        overlap: Number of overlap characters.

    Returns:
        Chunks with overlap applied.
    """
    result = [chunks[0]]
    for i in range(1, len(chunks)):
        prev_tail = chunks[i - 1][-overlap:]
        # Avoid duplicating text if the chunk already starts with the overlap
        if not chunks[i].startswith(prev_tail):
            result.append(prev_tail + chunks[i])
        else:
            result.append(chunks[i])
    return result
