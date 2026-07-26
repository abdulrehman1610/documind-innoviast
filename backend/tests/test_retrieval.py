"""
test_retrieval.py — Unit tests for the retrieval service and threshold gating.

DB setup/teardown and vector store reset are handled by conftest.py.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.models.db import Base, DocumentModel, ChunkModel
from app.services.retrieval import retrieve_context
from app.services.embeddings import embed
from app.services.vector_store import reset_vector_store, get_vector_store


@pytest.fixture()
def db_session():
    """Dedicated in-memory SQLite session for retrieval unit tests.

    These tests don't go through the FastAPI app, so they use their own
    engine instead of the conftest override.
    """
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    reset_vector_store(clear_disk=True)
    try:
        yield session
    finally:
        session.close()
        reset_vector_store(clear_disk=True)


def test_retrieve_empty_kb_returns_ungrounded(db_session):
    """Querying an empty knowledge base should return grounded=False."""
    chunks, grounded = retrieve_context("What is DocuMind?", db=db_session)
    assert grounded is False
    assert chunks == []


def test_retrieve_matching_context(db_session):
    """Querying matching context in KB should return grounded=True with metadata."""
    # Create document & chunk
    doc = DocumentModel(filename="test.txt", status="ready", num_chunks=1)
    db_session.add(doc)
    db_session.commit()

    chunk_text = "DocuMind working hours are 9:00 AM to 5:00 PM Monday through Friday."
    vec = embed([chunk_text])

    store = get_vector_store(dimension=vec.shape[1])
    faiss_id = store.add(vec)

    chunk = ChunkModel(
        document_id=doc.id,
        chunk_index=0,
        text=chunk_text,
        page_number=1,
        faiss_vector_id=faiss_id,
    )
    db_session.add(chunk)
    db_session.commit()

    # Query matching content
    chunks, grounded = retrieve_context("What are the working hours?", db=db_session, threshold=0.2)
    assert grounded is True
    assert len(chunks) > 0
    assert chunks[0]["filename"] == "test.txt"
    assert "9:00 AM to 5:00 PM" in chunks[0]["snippet"]


def test_retrieve_below_threshold_returns_ungrounded(db_session):
    """Querying completely irrelevant topic should fall below threshold."""
    doc = DocumentModel(filename="test.txt", status="ready", num_chunks=1)
    db_session.add(doc)
    db_session.commit()

    chunk_text = "The recipe requires 200g of flour, 2 eggs, and 100ml of milk."
    vec = embed([chunk_text])

    store = get_vector_store(dimension=vec.shape[1])
    faiss_id = store.add(vec)

    chunk = ChunkModel(
        document_id=doc.id,
        chunk_index=0,
        text=chunk_text,
        page_number=1,
        faiss_vector_id=faiss_id,
    )
    db_session.add(chunk)
    db_session.commit()

    # High threshold for completely unrelated topic
    chunks, grounded = retrieve_context(
        "Quantum mechanics and gravitational waves in black holes",
        db=db_session,
        threshold=0.6,
    )
    assert grounded is False
    assert chunks == []
