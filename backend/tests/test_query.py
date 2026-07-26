"""
test_query.py — Integration test for POST /query and GET /chat/{session_id} endpoints.

DB setup/teardown and dependency overrides are handled by conftest.py.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_query_empty_kb_returns_fallback():
    """Querying an empty knowledge base returns the fallback message and grounded=False."""
    response = client.post(
        "/query",
        json={"question": "What is DocuMind?", "session_id": "test_session_1"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["grounded"] is False
    assert "could not find relevant information" in data["answer"].lower()
    assert data["sources"] == []
    assert data["session_id"] == "test_session_1"


def test_query_history_persisted_and_retrieved():
    """Posting queries should persist chat turns into SQLite history."""
    session_id = "hist_session_123"

    # Post query 1
    r1 = client.post(
        "/query",
        json={"question": "What are the hours?", "session_id": session_id},
    )
    assert r1.status_code == 200

    # Fetch history
    history_res = client.get(f"/chat/{session_id}")
    assert history_res.status_code == 200
    hdata = history_res.json()

    assert hdata["session_id"] == session_id
    messages = hdata["messages"]
    assert len(messages) == 2  # 1 user + 1 assistant
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "What are the hours?"
    assert messages[1]["role"] == "assistant"


def test_query_rejects_empty_question():
    """Empty or whitespace question should return 400."""
    response = client.post(
        "/query",
        json={"question": "   ", "session_id": "s1"},
    )
    assert response.status_code == 400
