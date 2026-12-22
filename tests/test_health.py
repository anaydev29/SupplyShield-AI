"""Tests for health, readiness, system info, and middleware headers."""

from fastapi.testclient import TestClient


def test_root_endpoint(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["service"] == "SupplyShield AI"
    assert body["docs"] == "/docs"
    assert "X-Request-ID" in response.headers
    assert "X-Process-Time-Ms" in response.headers


def test_health_live(client: TestClient) -> None:
    response = client.get("/api/v1/health/live")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_health_ready_returns_ok_or_503(client: TestClient, monkeypatch) -> None:
    monkeypatch.setattr("app.api.v1.health.check_database_health", lambda: True)
    ok_resp = client.get("/api/v1/health/ready")
    assert ok_resp.status_code == 200
    assert ok_resp.json() == {"status": "ready", "database": "ok"}

    monkeypatch.setattr("app.api.v1.health.check_database_health", lambda: False)
    fail_resp = client.get("/api/v1/health/ready")
    assert fail_resp.status_code == 503
    assert fail_resp.json() == {"status": "degraded", "database": "unreachable"}


def test_system_info_exposes_safety_disclaimer(client: TestClient) -> None:
    response = client.get("/api/v1/health/info")
    assert response.status_code == 200
    body = response.json()
    assert body["default_currency"] == "INR"
    assert body["demo_mode"] is True
    assert "microbiological food safety" in body["safety_disclaimer"].lower()


def test_request_id_echoed_when_provided(client: TestClient) -> None:
    response = client.get("/api/v1/health/live", headers={"X-Request-ID": "req-abc-123"})
    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "req-abc-123"
