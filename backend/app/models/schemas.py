"""
DocuMind — Pydantic Request & Response Schemas

Enforces strict input validation and response payloads for API endpoints (Rules.md).
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Document Schemas
# ---------------------------------------------------------------------------
class DocumentBase(BaseModel):
    """Base fields for a document."""

    filename: str


class DocumentCreate(DocumentBase):
    """Fields required to create a document entry."""

    file_path: Optional[str] = None
    file_size_bytes: Optional[int] = None


class DocumentResponse(DocumentBase):
    """Payload returned when fetching document details."""

    id: int
    uploaded_at: datetime
    status: str
    num_chunks: int
    error_message: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class DocumentListResponse(BaseModel):
    """Payload returned for GET /documents."""

    documents: List[DocumentResponse]
    total: int


# ---------------------------------------------------------------------------
# Chunk Schemas
# ---------------------------------------------------------------------------
class ChunkResponse(BaseModel):
    """Chunk metadata and snippet details."""

    id: int
    document_id: int
    chunk_index: int
    text: str
    page_number: Optional[int] = None
    faiss_vector_id: int

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# Citation / Source Schema
# ---------------------------------------------------------------------------
class SourceCitation(BaseModel):
    """Source reference for a grounded answer."""

    document_id: int
    filename: str
    chunk_index: int
    snippet: str
    page_number: Optional[int] = None
    similarity_score: float = Field(..., ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Query Schemas
# ---------------------------------------------------------------------------
class QueryRequest(BaseModel):
    """Payload for POST /query endpoint."""

    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User natural language question",
    )
    session_id: str = Field(
        default="default_session",
        description="Session identifier for message history grouping",
    )


class QueryResponse(BaseModel):
    """Payload returned by POST /query endpoint."""

    question: str
    answer: str
    sources: List[SourceCitation] = Field(default_factory=list)
    grounded: bool = Field(
        ...,
        description="True if answered from retrieved context; False if fallback triggered",
    )
    session_id: str


# ---------------------------------------------------------------------------
# Chat Message Schemas
# ---------------------------------------------------------------------------
class ChatMessageResponse(BaseModel):
    """Single chat message history item."""

    id: int
    session_id: str
    role: str  # 'user' | 'assistant'
    content: str
    sources: Optional[List[SourceCitation]] = None
    is_grounded: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatHistoryResponse(BaseModel):
    """Payload for GET /chat/{session_id}."""

    session_id: str
    messages: List[ChatMessageResponse]


# ---------------------------------------------------------------------------
# Error Envelope Schema (Rules.md)
# ---------------------------------------------------------------------------
class ErrorEnvelope(BaseModel):
    """Standardized error envelope across all endpoints."""

    detail: str
    code: str
