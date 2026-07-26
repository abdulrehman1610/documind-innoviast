"""
DocuMind — Document Ingestion Router

``POST /ingest`` — validates uploaded file, extracts text, chunks, embeds,
stores chunks in SQLite, and adds vectors to the FAISS index.
"""

import logging
from typing import List

import fitz  # PyMuPDF
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.db import ChunkModel, DocumentModel
from app.models.schemas import DocumentResponse, ErrorEnvelope
from app.services.chunking import chunk_text
from app.services.embeddings import embed, get_embedding_dimension
from app.services.vector_store import get_vector_store

logger = logging.getLogger(__name__)

router = APIRouter(prefix="", tags=["ingestion"])

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}
MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024  # 20 MB (Rules.md: Security)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _validate_file(file: UploadFile) -> str:
    """Validate uploaded file type and size.

    Args:
        file: FastAPI ``UploadFile`` instance.

    Returns:
        str: Lowercase file extension (e.g. ``.pdf``).

    Raises:
        HTTPException: If file type or size is invalid.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required.")

    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )
    return ext


def _extract_text(content: bytes, ext: str, filename: str) -> List[dict]:
    """Extract text from file content.

    Args:
        content: Raw file bytes.
        ext: File extension (e.g. ``.pdf``).
        filename: Original filename for logging.

    Returns:
        List of dicts with ``text`` and optional ``page_number`` keys.
    """
    if ext == ".pdf":
        return _extract_pdf_text(content, filename)
    else:
        # Plain text / markdown
        decoded = content.decode("utf-8", errors="replace")
        return [{"text": decoded, "page_number": None}]


def _extract_pdf_text(content: bytes, filename: str) -> List[dict]:
    """Extract text from a PDF using PyMuPDF, page by page.

    Args:
        content: Raw PDF bytes.
        filename: Original filename for logging.

    Returns:
        List of dicts with ``text`` and ``page_number``.
    """
    pages = []
    try:
        doc = fitz.open(stream=content, filetype="pdf")
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text("text")
            if text and text.strip():
                pages.append({"text": text, "page_number": page_num + 1})
        doc.close()
    except Exception as e:
        logger.error("PDF extraction failed for %s: %s", filename, e)
        raise HTTPException(status_code=422, detail=f"Failed to extract text from PDF: {e}")

    if not pages:
        raise HTTPException(status_code=422, detail="PDF contains no extractable text.")

    return pages


# ---------------------------------------------------------------------------
# Endpoint
# ---------------------------------------------------------------------------
@router.post(
    "/ingest",
    response_model=DocumentResponse,
    responses={
        400: {"model": ErrorEnvelope, "description": "Invalid file type or empty upload"},
        422: {"model": ErrorEnvelope, "description": "Text extraction failed"},
        500: {"model": ErrorEnvelope, "description": "Internal processing error"},
    },
    summary="Upload and ingest a document into the knowledge base",
)
async def ingest_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> DocumentResponse:
    """Ingest a document: validate → extract text → chunk → embed → store.

    Accepts PDF, TXT, and MD files up to 20 MB.
    """
    # 1. Validate file type
    ext = _validate_file(file)

    # 2. Read file content and check size
    content = await file.read()
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"File too large ({len(content)} bytes). Maximum: {MAX_FILE_SIZE_BYTES} bytes.",
        )
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # 3. Create document record (status = processing)
    doc = DocumentModel(
        filename=file.filename,
        file_size_bytes=len(content),
        status="processing",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    try:
        # 4. Extract text (page-aware for PDFs)
        pages = _extract_text(content, ext, file.filename)

        # 5. Chunk all extracted text
        all_chunks: List[dict] = []  # {text, page_number}
        for page_info in pages:
            page_chunks = chunk_text(page_info["text"])
            for chunk in page_chunks:
                all_chunks.append({
                    "text": chunk,
                    "page_number": page_info.get("page_number"),
                })

        if not all_chunks:
            doc.status = "error"
            doc.error_message = "No text chunks produced from document."
            db.commit()
            raise HTTPException(status_code=422, detail="No text chunks produced from document.")

        # 6. Embed all chunks in a single batch (Rules.md: Performance)
        chunk_texts = [c["text"] for c in all_chunks]
        vectors = embed(chunk_texts)

        # 7. Add vectors to FAISS index
        dim = get_embedding_dimension()
        store = get_vector_store(dimension=dim)
        start_id = store.add(vectors)

        # 8. Store chunk metadata in SQLite
        chunk_models = []
        for i, chunk_info in enumerate(all_chunks):
            chunk_model = ChunkModel(
                document_id=doc.id,
                chunk_index=i,
                text=chunk_info["text"],
                page_number=chunk_info["page_number"],
                faiss_vector_id=start_id + i,
            )
            chunk_models.append(chunk_model)

        db.add_all(chunk_models)

        # 9. Update document status
        doc.status = "ready"
        doc.num_chunks = len(chunk_models)
        db.commit()
        db.refresh(doc)

        logger.info(
            "Ingested '%s': %d chunks, FAISS ids %d–%d",
            file.filename, len(chunk_models), start_id, start_id + len(chunk_models) - 1,
        )

        return DocumentResponse.model_validate(doc)

    except HTTPException:
        raise
    except Exception as e:
        doc.status = "error"
        doc.error_message = str(e)
        db.commit()
        logger.exception("Ingestion failed for '%s'", file.filename)
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {e}")
