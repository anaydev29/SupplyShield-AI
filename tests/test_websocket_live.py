"""Tests for authenticated, organization-isolated WebSocket live telemetry."""

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect


def _register(client: TestClient, slug: str, email: str) -> dict:
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "organization_name": f"Org {slug}",
            "organization_slug": slug,
            "full_name": f"Admin {slug}",
            "email": email,
            "password": "StrongPassword1",
        },
    )
    assert resp.status_code == 201
    return resp.json()


def test_websocket_rejects_missing_or_invalid_token(client: TestClient) -> None:
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/shipments/live"):
            pass

    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/shipments/live?token=invalid.jwt.token"):
            pass


def test_websocket_receives_same_org_telemetry_only(client: TestClient) -> None:
    org_a = _register(client, "ws-org-a", "wsa@org.example.com")
    org_b = _register(client, "ws-org-b", "wsb@org.example.com")
    tok_a = org_a["tokens"]["access_token"]
    tok_b = org_b["tokens"]["access_token"]

    prod = client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {tok_a}"},
        json={
            "name": "Potato",
            "category": "vegetable",
            "temp_zone": "cool",
            "optimal_temp_min_c": 7.0,
            "optimal_temp_max_c": 10.0,
            "typical_shelf_life_hours": 720,
        },
    ).json()
    shipment = client.post(
        "/api/v1/shipments",
        headers={"Authorization": f"Bearer {tok_a}"},
        json={
            "shipment_code": "SHP-WS-01",
            "origin_name": "Vaishali",
            "origin_lat": 25.68,
            "origin_lng": 85.15,
            "destination_name": "Patna",
            "destination_lat": 25.59,
            "destination_lng": 85.14,
            "items": [{"product_id": prod["id"], "quantity_kg": 2000.0}],
        },
    ).json()

    with client.websocket_connect(f"/ws/shipments/live?token={tok_a}") as ws_a:
        resp = client.post(
            f"/api/v1/shipments/{shipment['id']}/telemetry",
            headers={"Authorization": f"Bearer {tok_a}"},
            json={
                "latitude": 25.64,
                "longitude": 85.20,
                "temperature_c": 14.2,
                "reefer_fault": True,
            },
        )
        assert resp.status_code == 201
        event = ws_a.receive_json()
        assert event["event"] == "shipment.telemetry"
        assert event["data"]["shipment_id"] == shipment["id"]
        assert event["data"]["sensor_reading"]["temperature_c"] == 14.2

    # Ensure Org B cannot post telemetry to Org A's shipment
    assert (
        client.post(
            f"/api/v1/shipments/{shipment['id']}/telemetry",
            headers={"Authorization": f"Bearer {tok_b}"},
            json={"latitude": 25.64, "longitude": 85.20, "temperature_c": 10.0},
        ).status_code
        == 403
    )
