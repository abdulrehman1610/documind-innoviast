"""
test_db.py — Unit tests for database models, relationships, and session management.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.models.db import Base, DocumentModel, ChunkModel, ChatMessageModel


@pytest.fixture
def db_session():
    """In-memory SQLite database session fixture for testing."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_create_document_and_chunks(db_session):
    """Document creation with associated chunks should maintain relationship and cascade delete."""
    doc = DocumentModel(
        filename="test_manual.pdf",
        file_path="/path/to/test_manual.pdf",
        file_size_bytes=1024,
        status="ready",
        num_chunks=2,
    )
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    assert doc.id is not None
    assert doc.filename == "test_manual.pdf"
    assert doc.status == "ready"

    # Add chunks
    chunk1 = ChunkModel(
        document_id=doc.id,
        chunk_index=0,
        text="This is chunk 1 content.",
        page_number=1,
        faiss_vector_id=0,
    )
    chunk2 = ChunkModel(
        document_id=doc.id,
        chunk_index=1,
        text="This is chunk 2 content.",
        page_number=2,
        faiss_vector_id=1,
    )
    db_session.add_all([chunk1, chunk2])
    db_session.commit()

    db_session.refresh(doc)
    assert len(doc.chunks) == 2
    assert doc.chunks[0].text == "This is chunk 1 content."
    assert doc.chunks[1].text == "This is chunk 2 content."

    # Test cascade delete
    db_session.delete(doc)
    db_session.commit()

    remaining_chunks = db_session.query(ChunkModel).filter_by(document_id=doc.id).all()
    assert len(remaining_chunks) == 0


def test_create_chat_message(db_session):
    """ChatMessageModel creation and query by session_id."""
    msg1 = ChatMessageModel(
        session_id="session_abc",
        role="user",
        content="What is DocuMind?",
        is_grounded=True,
    )
    msg2 = ChatMessageModel(
        session_id="session_abc",
        role="assistant",
        content="DocuMind is a RAG assistant.",
        sources_json='[{"filename": "doc.pdf", "snippet": "RAG assistant"}]',
        is_grounded=True,
    )
    db_session.add_all([msg1, msg2])
    db_session.commit()

    history = (
        db_session.query(ChatMessageModel)
        .filter_by(session_id="session_abc")
        .order_by(ChatMessageModel.created_at.asc())
        .all()
    )

    assert len(history) == 2
    assert history[0].role == "user"
    assert history[1].role == "assistant"
    assert history[1].is_grounded is True
