"""Endpoint tests via FastAPI's TestClient."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_ok():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_sort_ticket_happy_path():
    payload = {
        "ticket_id": "T-001",
        "channel": "app",
        "locale": "en",
        "message": "I sent 5000 taka to a wrong number this morning, please help me get it back",
    }
    resp = client.post("/sort-ticket", json=payload)
    assert resp.status_code == 200

    body = resp.json()
    assert body["ticket_id"] == "T-001"  # echoed back
    assert body["case_type"] == "wrong_transfer"
    assert body["severity"] == "high"
    assert body["department"] == "dispute_resolution"
    assert isinstance(body["human_review_required"], bool)
    assert 0.0 <= body["confidence"] <= 1.0
    assert body["agent_summary"]


def test_phishing_sets_human_review():
    resp = client.post(
        "/sort-ticket",
        json={"ticket_id": "T-003", "message": "Someone called asking my OTP, is that bKash?"},
    )
    body = resp.json()
    assert body["case_type"] == "phishing_or_social_engineering"
    assert body["severity"] == "critical"
    assert body["human_review_required"] is True


def test_missing_required_field_is_rejected():
    # No `message` -> validation error.
    resp = client.post("/sort-ticket", json={"ticket_id": "T-009"})
    assert resp.status_code == 422


def test_optional_fields_can_be_omitted():
    resp = client.post(
        "/sort-ticket",
        json={"ticket_id": "T-010", "message": "App crashed when I opened it"},
    )
    assert resp.status_code == 200
    assert resp.json()["case_type"] == "other"
