"""Integration tests for rescue case creation and LangGraph execution API."""

from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient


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
    assert resp.status_code == 201, resp.text
    return resp.json()


def _hdr(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_run_rescue_agent_pauses_at_approval_and_isolates_orgs(client: TestClient) -> None:
    org_a = _register(client, "agent-a", "aa@org.example.com")
    org_b = _register(client, "agent-b", "ab@org.example.com")
    tok_a = org_a["tokens"]["access_token"]
    tok_b = org_b["tokens"]["access_token"]

    prod = client.post(
        "/api/v1/products",
        headers=_hdr(tok_a),
        json={
            "name": "Tomato",
            "category": "vegetable",
            "temp_zone": "cool",
            "optimal_temp_min_c": 10.0,
            "optimal_temp_max_c": 13.0,
            "typical_shelf_life_hours": 168,
        },
    ).json()
    client.post(
        "/api/v1/warehouses",
        headers=_hdr(tok_a),
        json={
            "name": "Patna Cool Hub A",
            "city": "Patna",
            "latitude": 25.62,
            "longitude": 85.17,
            "temp_zone": "cool",
            "cost_per_kg_day_inr": 0.84,
            "total_capacity_kg": 8000.0,
            "available_capacity_kg": 6000.0,
        },
    )
    buyer = client.post(
        "/api/v1/buyers",
        headers=_hdr(tok_a),
        json={
            "name": "Retailer A",
            "buyer_type": "retailer",
            "city": "Patna",
            "latitude": 25.61,
            "longitude": 85.12,
        },
    ).json()
    client.post(
        f"/api/v1/buyers/{buyer['id']}/orders",
        headers=_hdr(tok_a),
        json={
            "product_id": prod["id"],
            "requested_qty_kg": 1000.0,
            "offered_price_per_kg_inr": 23.0,
            "commitment_status": "confirmed",
        },
    )

    shipment = client.post(
        "/api/v1/shipments",
        headers=_hdr(tok_a),
        json={
            "shipment_code": "SHP-AGENT-1",
            "origin_name": "Vaishali Hub",
            "origin_lat": 25.6892,
            "origin_lng": 85.1489,
            "destination_name": "Patna Mandi",
            "destination_lat": 25.5941,
            "destination_lng": 85.1376,
            "eta_original": (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat(),
            "items": [{"product_id": prod["id"], "quantity_kg": 5000.0}],
        },
    ).json()
    client.post(
        f"/api/v1/shipments/{shipment['id']}/telemetry",
        headers=_hdr(tok_a),
        json={
            "latitude": 25.6355,
            "longitude": 85.2055,
            "temperature_c": 19.5,
            "humidity_pct": 70.0,
            "reefer_fault": True,
            "eta_current": (datetime.now(timezone.utc) + timedelta(hours=12)).isoformat(),
        },
    )

    case = client.post(
        "/api/v1/rescue-cases",
        headers=_hdr(tok_a),
        json={
            "case_code": "RC-AGENT-1",
            "shipment_id": shipment["id"],
            "trigger_reason": "Temperature spike + severe delay",
        },
    )
    assert case.status_code == 201, case.text
    case_id = case.json()["id"]

    run_resp = client.post(f"/api/v1/rescue-cases/{case_id}/run-agent", headers=_hdr(tok_a))
    assert run_resp.status_code == 200, run_resp.text
    body = run_resp.json()
    assert body["paused_for_approval"] is True
    assert body["status"] == "awaiting_approval"
    assert body["grounding_passed"] is True
    assert len(body["recommendations"]) == 3

    detail = client.get(f"/api/v1/rescue-cases/{case_id}", headers=_hdr(tok_a)).json()
    assert len(detail["agent_runs"]) >= 6

    # Org B cannot read or invoke Org A's rescue case
    assert client.get(f"/api/v1/rescue-cases/{case_id}", headers=_hdr(tok_b)).status_code == 403
    assert (
        client.post(f"/api/v1/rescue-cases/{case_id}/run-agent", headers=_hdr(tok_b)).status_code
        == 403
    )
