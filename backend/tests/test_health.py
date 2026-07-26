"""
test_health.py — Smoke test for the /health endpoint.

Phase 0 completion criteria: /health returns 200 with {"status": "ok"}.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    """GET /health should return 200 with status ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
