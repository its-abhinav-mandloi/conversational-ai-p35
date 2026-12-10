"""End-to-end FastAPI endpoint tests for /health, /sessions, /chat, /traces, and /docs."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from agri_navigator.api import create_app


def test_health_and_docs_endpoints(api_client) -> None:
    health_resp = api_client.get("/health")
    assert health_resp.status_code == 200
    health = health_resp.json()
    assert health["status"] == "ok"
    assert health["sqlite_ok"] is True
    assert health["chroma_ok"] is True
    assert health["indexed_chunks"] == 24
    assert "wheat" in health["supported_crops"]

    docs_resp = api_client.get("/docs")
    assert docs_resp.status_code == 200


def test_session_lifecycle_chat_and_traces(api_client) -> None:
    create_resp = api_client.post("/sessions")
    assert create_resp.status_code == 201
    session_id = create_resp.json()["session_id"]

    chat_resp = api_client.post(
        "/chat",
        json={
            "session_id": session_id,
            "message": "What is Alternate Wetting and Drying in rice?",
        },
    )
    assert chat_resp.status_code == 200
    body = chat_resp.json()
    assert body["action"] == "RETRIEVE_AND_ANSWER"
    assert body["active_crop_type"] == "rice"
    assert body["refused"] is False
    assert any(c["source_id"] == "DOC-RICE-01#sec-1" for c in body["citations"])
    assert body["trace"]["citation_validation_passed"] is True

    detail_resp = api_client.get(f"/sessions/{session_id}")
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["turn_count"] == 1
    assert detail["active_crop_type"] == "rice"
    assert len(detail["messages"]) == 2

    traces_resp = api_client.get(f"/sessions/{session_id}/traces")
    assert traces_resp.status_code == 200
    traces = traces_resp.json()
    assert len(traces) == 1
    assert traces[0]["selected_action"] == "RETRIEVE_AND_ANSWER"


def test_app_initializes_storage_only_at_startup(test_settings):
    app = create_app(test_settings)
    assert not hasattr(app.state, "container")
    assert not test_settings.sqlite_path.exists()
    assert not test_settings.chroma_dir.exists()
    with TestClient(app) as client:
        assert client.get("/health").json()["status"] == "ok"
        assert test_settings.sqlite_path.exists()
        assert app.state.container.repository.db_path == test_settings.sqlite_path


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"message": "hello"},
        {"message": None},
        {"message": "x" * 2001},
        {"message": "hello", "llm_mode_override": "unsupported"},
    ],
)
def test_invalid_chat_payload_does_not_change_session(api_client, payload):
    session_id = api_client.post("/sessions").json()["session_id"]
    before = api_client.get(f"/sessions/{session_id}").json()
    body = {"session_id": session_id, **payload}
    if payload == {"message": "hello"}:
        body.pop("session_id")
    response = api_client.post("/chat", json=body)
    assert response.status_code == 422
    assert response.json()["detail"]
    assert api_client.get(f"/sessions/{session_id}").json() == before
    assert api_client.get(f"/sessions/{session_id}/traces").json() == []


def test_unknown_session_traces_return_404(api_client):
    response = api_client.get("/sessions/sess-does-not-exist/traces")
    assert response.status_code == 404
    assert "Unknown session_id" in response.json()["detail"]


def test_rejected_turn_preserves_pending_clarification(api_client):
    session_id = api_client.post("/sessions").json()["session_id"]
    response = api_client.post(
        "/chat",
        json={
            "session_id": session_id,
            "message": "Why are lower leaves turning yellow?",
        },
    )
    assert response.json()["action"] == "CLARIFY_CROP"
    before = api_client.get(f"/sessions/{session_id}").json()
    traces = api_client.get(f"/sessions/{session_id}/traces").json()
    rejected = api_client.post("/chat", json={"session_id": session_id, "message": "   "})
    assert rejected.status_code == 400
    assert api_client.get(f"/sessions/{session_id}").json() == before
    assert api_client.get(f"/sessions/{session_id}/traces").json() == traces


def test_chat_returns_409_when_session_conflict_retries_are_exhausted(api_client) -> None:
    """Exhausted StaleSessionStateError retries map to HTTP 409, not an unhandled 500."""
    from agri_navigator.repository import StaleSessionStateError

    session_id = api_client.post("/sessions").json()["session_id"]
    repository = api_client.app.state.container.repository
    attempts: list[int] = []

    def always_stale(**kwargs) -> None:
        attempts.append(kwargs["turn_number"])
        raise StaleSessionStateError("conflict")

    original_record_turn = repository.record_turn
    repository.record_turn = always_stale
    try:
        resp = api_client.post(
            "/chat",
            json={"session_id": session_id, "message": "Tell me about wheat irrigation"},
        )
    finally:
        repository.record_turn = original_record_turn

    assert resp.status_code == 409
    assert "send it again" in resp.json()["detail"]
    assert len(attempts) == 3
    # Nothing was saved, and the same message succeeds once the conflict is gone.
    assert api_client.get(f"/sessions/{session_id}").json()["turn_count"] == 0
    retry = api_client.post(
        "/chat",
        json={"session_id": session_id, "message": "Tell me about wheat irrigation"},
    )
    assert retry.status_code == 200
