"""Basic webhook and API tests (no external services required)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["service"] == "DANTI"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_vapi_webhook_ignores_unknown_event():
    response = client.post("/vapi/webhook", json={"message": {"type": "speech-update"}})
    assert response.status_code == 200
    assert response.json()["status"] == "ignored"


def test_vapi_function_call_without_calendar_config():
    response = client.post("/vapi/webhook", json={
        "message": {
            "type": "function-call",
            "functionCall": {
                "name": "check_availability",
                "parameters": {"calendar_id": "clinic@group.calendar.google.com",
                               "day": "2026-07-15T00:00:00"},
            },
        }
    })
    assert response.status_code == 200
    assert "error" in response.json()


def test_vapi_unknown_function():
    response = client.post("/vapi/webhook", json={
        "message": {
            "type": "function-call",
            "functionCall": {"name": "does_not_exist", "parameters": {}},
        }
    })
    assert response.status_code == 200
    assert "error" in response.json()


def test_calendar_availability_returns_503_when_not_configured():
    response = client.post("/calendar/availability", json={
        "calendar_id": "clinic@group.calendar.google.com",
        "day": "2026-07-15T00:00:00",
    })
    assert response.status_code == 503


def test_end_of_call_report_without_smtp():
    response = client.post("/vapi/webhook", json={
        "message": {
            "type": "end-of-call-report",
            "transcript": "Bonjour, je voudrais un rendez-vous pour un détartrage.",
            "summary": "Demande de rendez-vous pour détartrage.",
        }
    })
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "processed"
    assert body["summary_sent"] is False  # SMTP not configured in tests
