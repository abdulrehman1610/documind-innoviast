"""
DocuMind — Document Management Router

- ``GET /documents`` — list all uploaded documents.
- ``DELETE /documents/{id}`` — deletes a document, its chunks from SQLite,
  and rebuilds the FAISS vector index from all remaining chunks.
"""

import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.db import ChunkModel, DocumentModel
from app.models.schemas import DocumentListResponse, DocumentResponse, ErrorEnvelope
from app.services.embeddings import embed
from app.services.vector_store import get_vector_store

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get(
    "",
    response_model=DocumentListResponse,
    summary="List all uploaded documents",
)
async def list_documents(db: Session = Depends(get_db)) -> DocumentListResponse:
    """Retrieve details of all uploaded documents in the knowledge base."""
    docs = db.query(DocumentModel).order_by(DocumentModel.uploaded_at.desc()).all()
    parsed_docs = [DocumentResponse.model_validate(d) for d in docs]
    return DocumentListResponse(
        documents=parsed_docs,
        total=len(parsed_docs),
    )


@router.delete(
    "/{document_id}",
    response_model=dict,
    responses={
        404: {"model": ErrorEnvelope, "description": "Document not found"},
        500: {"model": ErrorEnvelope, "description": "Failed to delete document or rebuild index"},
    },
    summary="Delete a document and rebuild the vector store index",
)
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
) -> dict:
    """Delete a document from the database and rebuild the FAISS vector index."""
    doc = db.query(DocumentModel).filter(DocumentModel.id == document_id).first()
    if not doc:
        raise HTTPException(
            status_code=404,
            detail=f"Document with ID {document_id} not found.",
        )

    filename = doc.filename
    logger.info("Starting deletion of document '%s' (ID: %d)", filename, document_id)

    try:
        # 1. Delete document from SQLite (foreign key cascade deletes Chunks)
        db.delete(doc)
        db.commit()

        # 2. Fetch all remaining chunks to rebuild the FAISS index
        remaining_chunks = (
            db.query(ChunkModel)
            .order_by(ChunkModel.id.asc())
            .all()
        )

        store = get_vector_store()

        if not remaining_chunks:
            # If no chunks remain, rebuild with an empty vector array
            logger.info("No documents remain in knowledge base. Rebuilding empty FAISS index.")
            import numpy as np
            empty_vectors = np.empty((0, store.index.d), dtype=np.float32)
            store.rebuild(empty_vectors)
        else:
            # Re-embed all remaining chunks to reconstruct the index
            # This is self-healing, deterministic, and extremely fast for local deployment scale
            chunk_texts = [c.text for c in remaining_chunks]
            logger.info("Rebuilding FAISS vector store with %d remaining chunks...", len(chunk_texts))
            vectors = embed(chunk_texts)
            store.rebuild(vectors)

            # Update faiss_vector_id values in DB to align with the new FAISS indices (0 to N-1)
            for i, chunk in enumerate(remaining_chunks):
                chunk.faiss_vector_id = i
            db.commit()

        logger.info("Successfully deleted document '%s' and rebuilt FAISS index.", filename)
        return {"detail": f"Document '{filename}' successfully deleted and index rebuilt."}

    except Exception as e:
        logger.exception("Error deleting document (ID: %d)", document_id)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete document or rebuild index: {e}",
        )
