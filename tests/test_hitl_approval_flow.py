"""End-to-end HITL approval, notification, verification, and audit-log tests."""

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


def _setup_awaiting_case(client: TestClient, tok: str, code_suffix: str) -> tuple[str, str, str]:
    prod_resp = client.post(
        "/api/v1/products",
        headers=_hdr(tok),
        json={
            "name": f"Tomato-{code_suffix}",
            "category": "vegetable",
            "temp_zone": "cool",
            "optimal_temp_min_c": 10.0,
            "optimal_temp_max_c": 13.0,
            "typical_shelf_life_hours": 168,
        },
    )
    prod = prod_resp.json()
    client.post(
        "/api/v1/warehouses",
        headers=_hdr(tok),
        json={
            "name": f"Patna Hub {code_suffix}",
            "city": "Patna",
            "latitude": 25.62,
            "longitude": 85.17,
            "temp_zone": "cool",
            "cost_per_kg_day_inr": 0.84,
            "total_capacity_kg": 8000.0,
            "available_capacity_kg": 6000.0,
        },
    )
    shipment = client.post(
        "/api/v1/shipments",
        headers=_hdr(tok),
        json={
            "shipment_code": f"SHP-E2E-{code_suffix}",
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
    client.patch(
        f"/api/v1/shipments/{shipment['id']}/status",
        headers=_hdr(tok),
        json={"status": "dispatched"},
    )
    client.patch(
        f"/api/v1/shipments/{shipment['id']}/status",
        headers=_hdr(tok),
        json={"status": "in_transit"},
    )
    client.post(
        f"/api/v1/shipments/{shipment['id']}/telemetry",
        headers=_hdr(tok),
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
        headers=_hdr(tok),
        json={
            "case_code": f"RC-E2E-{code_suffix}",
            "shipment_id": shipment["id"],
            "trigger_reason": "Temperature spike + severe delay",
        },
    ).json()
    run_out = client.post(
        f"/api/v1/rescue-cases/{case['id']}/run-agent",
        headers=_hdr(tok),
    ).json()
    assert run_out["paused_for_approval"] is True
    return case["id"], shipment["id"], run_out["recommendations"][0]["id"]


def test_full_approve_notify_verify_close_and_audit(client: TestClient) -> None:
    org_a = _register(client, "e2e-a", "a@e2e.example.com")
    org_b = _register(client, "e2e-b", "b@e2e.example.com")
    tok_a = org_a["tokens"]["access_token"]
    tok_b = org_b["tokens"]["access_token"]

    case_id, shipment_id, rec_id = _setup_awaiting_case(client, tok_a, "1")

    # Viewer cannot approve
    client.post(
        "/api/v1/users",
        headers=_hdr(tok_a),
        json={
            "full_name": "Viewer",
            "email": "viewer@e2e.example.com",
            "password": "ViewerPassword1",
            "role": "viewer",
        },
    )
    viewer_tok = client.post(
        "/api/v1/auth/login",
        json={"email": "viewer@e2e.example.com", "password": "ViewerPassword1"},
    ).json()["tokens"]["access_token"]

    assert (
        client.post(
            f"/api/v1/rescue-cases/{case_id}/approve",
            headers=_hdr(viewer_tok),
            json={"decision": "approved", "recommendation_id": rec_id},
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/api/v1/rescue-cases/{case_id}/approve",
            headers=_hdr(tok_b),
            json={"decision": "approved", "recommendation_id": rec_id},
        ).status_code
        == 403
    )

    # Ops admin approves -> case moves to VERIFYING, shipment RESCUED, notifications recorded
    approved = client.post(
        f"/api/v1/rescue-cases/{case_id}/approve",
        headers=_hdr(tok_a),
        json={"decision": "approved", "recommendation_id": rec_id, "notes": "Proceed with Hub A"},
    )
    assert approved.status_code == 200, approved.text
    detail = client.get(f"/api/v1/rescue-cases/{case_id}", headers=_hdr(tok_a)).json()
    assert detail["status"] == "verifying"
    assert len(detail["notifications"]) == 2
    assert all(n["status"] == "simulated" for n in detail["notifications"])

    shp = client.get(f"/api/v1/shipments/{shipment_id}", headers=_hdr(tok_a)).json()
    assert shp["status"] == "rescued"

    # Double-approve must fail with 409
    assert (
        client.post(
            f"/api/v1/rescue-cases/{case_id}/approve",
            headers=_hdr(tok_a),
            json={"decision": "approved"},
        ).status_code
        == 409
    )

    # Verify passed -> CLOSED & shipment DELIVERED
    verified = client.post(
        f"/api/v1/rescue-cases/{case_id}/verify",
        headers=_hdr(tok_a),
        json={"quantity_verified_kg": 4950.0, "quality_passed": True, "notes": "Grade A intact"},
    )
    assert verified.status_code == 200, verified.text
    assert (
        client.get(f"/api/v1/rescue-cases/{case_id}", headers=_hdr(tok_a)).json()["status"]
        == "closed"
    )
    assert (
        client.get(f"/api/v1/shipments/{shipment_id}", headers=_hdr(tok_a)).json()["status"]
        == "delivered"
    )

    # Audit logs strictly org-scoped and contain full lifecycle actions
    audit_a = client.get("/api/v1/audit-logs", headers=_hdr(tok_a)).json()
    actions = {row["action"] for row in audit_a}
    assert "rescue_case.created" in actions
    assert "rescue_agent.executed" in actions
    assert "rescue_case.approved" in actions
    assert "rescue_case.verified" in actions

    audit_b = client.get("/api/v1/audit-logs", headers=_hdr(tok_b)).json()
    assert all(row["organization_id"] == org_b["organization"]["id"] for row in audit_b)


def test_reject_sends_no_notifications_and_failed_verify_escalates(client: TestClient) -> None:
    org = _register(client, "e2e-esc", "esc@e2e.example.com")
    tok = org["tokens"]["access_token"]

    case_rej, _, _ = _setup_awaiting_case(client, tok, "2")
    assert (
        client.post(
            f"/api/v1/rescue-cases/{case_rej}/approve",
            headers=_hdr(tok),
            json={"decision": "rejected", "notes": "Cost too high"},
        ).status_code
        == 200
    )
    rej_detail = client.get(f"/api/v1/rescue-cases/{case_rej}", headers=_hdr(tok)).json()
    assert rej_detail["status"] == "escalated"
    assert rej_detail["notifications"] == []

    case_fail, _, rec_id = _setup_awaiting_case(client, tok, "3")
    client.post(
        f"/api/v1/rescue-cases/{case_fail}/approve",
        headers=_hdr(tok),
        json={"decision": "approved", "recommendation_id": rec_id},
    )
    client.post(
        f"/api/v1/rescue-cases/{case_fail}/verify",
        headers=_hdr(tok),
        json={"quantity_verified_kg": 4200.0, "quality_passed": False, "notes": "Surface bruising"},
    )
    fail_detail = client.get(f"/api/v1/rescue-cases/{case_fail}", headers=_hdr(tok)).json()
    assert fail_detail["status"] == "escalated"
