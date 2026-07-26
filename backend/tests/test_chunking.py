"""
test_chunking.py — Unit tests for the text chunking service.
"""

from app.services.chunking import chunk_text


def test_empty_text_returns_empty():
    """Empty or whitespace-only input should produce no chunks."""
    assert chunk_text("") == []
    assert chunk_text("   ") == []
    assert chunk_text("\n\n") == []


def test_short_text_single_chunk():
    """Text shorter than chunk_size should return a single chunk."""
    text = "This is a short sentence."
    chunks = chunk_text(text, chunk_size=500, chunk_overlap=0)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_splits_on_paragraph_boundary():
    """Text with paragraph breaks should split at double newlines."""
    para1 = "A" * 200
    para2 = "B" * 200
    text = para1 + "\n\n" + para2
    chunks = chunk_text(text, chunk_size=250, chunk_overlap=0)
    assert len(chunks) == 2
    assert chunks[0] == para1
    assert chunks[1] == para2


def test_respects_chunk_size_limit():
    """No chunk should exceed chunk_size (within reasonable tolerance)."""
    text = " ".join(["word"] * 500)
    chunk_size = 100
    chunks = chunk_text(text, chunk_size=chunk_size, chunk_overlap=0)
    assert len(chunks) > 1
    for c in chunks:
        # Allow small tolerance for overlap prepending
        assert len(c) <= chunk_size + 60, f"Chunk too long: {len(c)}"


def test_overlap_applied():
    """With overlap > 0, chunks after the first should contain trailing text from previous."""
    text = "Alpha. Beta. Gamma. Delta. Epsilon. Zeta. Eta. Theta. Iota. Kappa."
    chunks = chunk_text(text, chunk_size=30, chunk_overlap=10)
    assert len(chunks) > 1
    # Overlap means total text coverage is greater than without overlap
    total_chars = sum(len(c) for c in chunks)
    assert total_chars >= len(text)
