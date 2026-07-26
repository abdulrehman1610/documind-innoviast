"""
DocuMind — Query & Chat Router

- ``POST /query`` — orchestrates retrieval → (threshold gate | generation) → SQLite message persistence.
- ``GET /chat/{session_id}`` — retrieves session message history.
"""

import json
import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.db import ChatMessageModel
from app.models.schemas import (
    ChatHistoryResponse,
    ChatMessageResponse,
    ErrorEnvelope,
    QueryRequest,
    QueryResponse,
    SourceCitation,
)
from app.services.generation import GenerationService
from app.services.retrieval import retrieve_context

logger = logging.getLogger(__name__)

router = APIRouter(prefix="", tags=["chat"])

# Singleton generation service instance
_gen_service = GenerationService()


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@router.post(
    "/query",
    response_model=QueryResponse,
    responses={
        400: {"model": ErrorEnvelope, "description": "Invalid query format"},
        500: {"model": ErrorEnvelope, "description": "Processing error"},
    },
    summary="Query the knowledge base with grounded answer and fallback",
)
async def query_knowledge_base(
    payload: QueryRequest,
    db: Session = Depends(get_db),
) -> QueryResponse:
    """Accept user question, retrieve context, generate grounded answer, and persist chat history."""
    question = payload.question.strip()
    session_id = payload.session_id.strip() or "default_session"

    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty or whitespace-only.")

    # 1. Retrieve context chunks and check similarity threshold
    context_chunks, is_grounded = retrieve_context(query=question, db=db)

    # 2. Generate answer via Groq LLM (or return fallback if below threshold)
    generation_result = _gen_service.generate_grounded_answer(
        question=question,
        context_chunks=context_chunks,
        is_grounded=is_grounded,
    )

    answer_text = generation_result["answer"]
    final_sources = generation_result["sources"]
    final_grounded = generation_result["grounded"]

    # 3. Format sources into Pydantic models for response and JSON serialization
    source_citations = [
        SourceCitation(
            document_id=c["document_id"],
            filename=c["filename"],
            chunk_index=c["chunk_index"],
            snippet=c["snippet"],
            page_number=c.get("page_number"),
            similarity_score=c["similarity_score"],
        )
        for c in final_sources
    ]

    sources_json_str = (
        json.dumps([sc.model_dump() for sc in source_citations])
        if source_citations
        else None
    )

    # 4. Persist user question and assistant answer to SQLite (Rules.md: Chat History)
    user_msg = ChatMessageModel(
        session_id=session_id,
        role="user",
        content=question,
        is_grounded=True,
    )
    assistant_msg = ChatMessageModel(
        session_id=session_id,
        role="assistant",
        content=answer_text,
        sources_json=sources_json_str,
        is_grounded=final_grounded,
    )
    db.add_all([user_msg, assistant_msg])
    db.commit()

    logger.info(
        "Query handled session='%s' grounded=%s sources_count=%d",
        session_id, final_grounded, len(source_citations),
    )

    return QueryResponse(
        question=question,
        answer=answer_text,
        sources=source_citations,
        grounded=final_grounded,
        session_id=session_id,
    )


@router.get(
    "/chat/{session_id}",
    response_model=ChatHistoryResponse,
    summary="Get chat history for a session",
)
async def get_chat_history(
    session_id: str,
    db: Session = Depends(get_db),
) -> ChatHistoryResponse:
    """Retrieve all past messages for a given session ID in chronological order."""
    messages = (
        db.query(ChatMessageModel)
        .filter(ChatMessageModel.session_id == session_id)
        .order_by(ChatMessageModel.created_at.asc())
        .all()
    )

    parsed_messages = []
    for msg in messages:
        sources_list = None
        if msg.sources_json:
            try:
                raw_sources = json.loads(msg.sources_json)
                sources_list = [SourceCitation(**s) for s in raw_sources]
            except Exception:
                sources_list = None

        parsed_messages.append(
            ChatMessageResponse(
                id=msg.id,
                session_id=msg.session_id,
                role=msg.role,
                content=msg.content,
                sources=sources_list,
                is_grounded=msg.is_grounded,
                created_at=msg.created_at,
            )
        )

    return ChatHistoryResponse(
        session_id=session_id,
        messages=parsed_messages,
    )
