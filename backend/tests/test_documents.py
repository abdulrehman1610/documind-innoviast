"""
test_documents.py — Integration tests for document listing and deletion endpoints.
"""

from fastapi.testclient import TestClient

from app.main import app
from app.services.vector_store import get_vector_store
from app.services.embeddings import embed

client = TestClient(app)


def test_list_documents_empty():
    """GET /documents should return an empty list when no documents are uploaded."""
    response = client.get("/documents")
    assert response.status_code == 200
    data = response.json()
    assert data["documents"] == []
    assert data["total"] == 0


def test_delete_document_and_rebuild_index():
    """Deleting a document should remove its SQLite rows and update/rebuild the FAISS index."""
    # 1. Ingest a document
    r1 = client.post(
        "/ingest",
        files={"file": ("doc_to_delete.txt", b"This is text to be deleted later.", "text/plain")},
    )
    assert r1.status_code == 200
    doc_id = r1.json()["id"]

    # Ingest a second document that should survive
    r2 = client.post(
        "/ingest",
        files={"file": ("doc_to_keep.txt", b"This is important permanent info.", "text/plain")},
    )
    assert r2.status_code == 200

    # Ensure FAISS index is populated
    store = get_vector_store()
    assert store.total_vectors == 2

    # 2. Check listing
    list_res = client.get("/documents")
    assert list_res.status_code == 200
    assert list_res.json()["total"] == 2

    # 3. Delete the first document
    del_res = client.delete(f"/documents/{doc_id}")
    assert del_res.status_code == 200
    assert "successfully deleted" in del_res.json()["detail"]

    # 4. Check listing has updated
    list_res2 = client.get("/documents")
    assert list_res2.status_code == 200
    assert list_res2.json()["total"] == 1
    assert list_res2.json()["documents"][0]["filename"] == "doc_to_keep.txt"

    # 5. Verify FAISS index has rebuilt down to 1 vector
    assert store.total_vectors == 1

    # 6. Verify that query matching deleted content falls back (no longer grounded)
    query_res = client.post(
        "/query",
        json={"question": "What text is deleted later?", "session_id": "s1"},
    )
    assert query_res.status_code == 200
    assert query_res.json()["grounded"] is False
    assert "could not find relevant information" in query_res.json()["answer"].lower()


def test_delete_nonexistent_document_returns_404():
    """Deleting a nonexistent document ID should return 404."""
    response = client.delete("/documents/99999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()
