"""
test_ingest.py — Integration test for the full ingestion pipeline.

Tests the /ingest endpoint end-to-end: upload → extract → chunk → embed → store.
DB setup/teardown and dependency overrides are handled by conftest.py.
"""

import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

# Path to sample KB docs
SAMPLE_KB = Path(__file__).resolve().parent.parent / "sample_kb"


def test_ingest_txt_file():
    """Uploading a .txt file should create document and chunk rows."""
    txt_path = SAMPLE_KB / "company_policy.txt"
    if not txt_path.exists():
        pytest.skip("Sample KB file not found")

    with open(txt_path, "rb") as f:
        response = client.post(
            "/ingest",
            files={"file": ("company_policy.txt", f, "text/plain")},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "company_policy.txt"
    assert data["status"] == "ready"
    assert data["num_chunks"] > 0


def test_ingest_md_file():
    """Uploading a .md file should create document and chunk rows."""
    md_path = SAMPLE_KB / "documind_guide.md"
    if not md_path.exists():
        pytest.skip("Sample KB file not found")

    with open(md_path, "rb") as f:
        response = client.post(
            "/ingest",
            files={"file": ("documind_guide.md", f, "text/markdown")},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "documind_guide.md"
    assert data["status"] == "ready"
    assert data["num_chunks"] > 0


def test_ingest_rejects_unsupported_type():
    """Uploading an unsupported file type should return 400."""
    response = client.post(
        "/ingest",
        files={"file": ("image.png", b"fake image data", "image/png")},
    )
    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]


def test_ingest_rejects_empty_file():
    """Uploading an empty file should return 400."""
    response = client.post(
        "/ingest",
        files={"file": ("empty.txt", b"", "text/plain")},
    )
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()
