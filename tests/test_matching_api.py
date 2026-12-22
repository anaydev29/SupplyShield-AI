"""Integration tests for warehouse discovery, split-buyer matching, routes, and weather."""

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


def test_warehouse_nearby_filters_and_org_isolation(client: TestClient) -> None:
    org_a = _register(client, "wh-a", "wha@org.example.com")
    org_b = _register(client, "wh-b", "whb@org.example.com")
    tok_a = org_a["tokens"]["access_token"]
    tok_b = org_b["tokens"]["access_token"]

    # Create cool (Patna), chilled (Patna), and far cool (Delhi) warehouses
    for name, city, lat, lng, zone, avail in [
        ("Patna Cool Hub", "Patna", 25.62, 85.17, "cool", 6000.0),
        ("Patna Chilled Hub", "Patna", 25.61, 85.16, "chilled", 6000.0),
        ("Delhi Far Hub", "Delhi", 28.61, 77.20, "cool", 9000.0),
    ]:
        r = client.post(
            "/api/v1/warehouses",
            headers=_hdr(tok_a),
            json={
                "name": name,
                "city": city,
                "latitude": lat,
                "longitude": lng,
                "temp_zone": zone,
                "cost_per_kg_day_inr": 0.80,
                "total_capacity_kg": 10000.0,
                "available_capacity_kg": avail,
            },
        )
        assert r.status_code == 201, r.text

    nearby = client.get(
        "/api/v1/warehouses/nearby?lat=25.60&lng=85.14&temp_zone=cool&min_kg=5000&radius_km=50&days=2",
        headers=_hdr(tok_a),
    )
    assert nearby.status_code == 200
    rows = nearby.json()
    assert len(rows) == 1
    assert rows[0]["name"] == "Patna Cool Hub"
    assert rows[0]["estimated_storage_cost_inr"] == 8000.0

    # Org B must not see Org A warehouses
    assert (
        client.get(
            "/api/v1/warehouses/nearby?lat=25.60&lng=85.14&radius_km=50",
            headers=_hdr(tok_b),
        ).json()
        == []
    )


def test_split_buyer_matching_1000kg_and_honest_shortfall(client: TestClient) -> None:
    org = _register(client, "buyer-match", "bm@org.example.com")
    tok = org["tokens"]["access_token"]

    prod = client.post(
        "/api/v1/products",
        headers=_hdr(tok),
        json={
            "name": "Tomato",
            "category": "vegetable",
            "temp_zone": "cool",
            "optimal_temp_min_c": 10.0,
            "optimal_temp_max_c": 13.0,
            "typical_shelf_life_hours": 168,
        },
    ).json()

    # Exact 1,000 kg across 4 buyers (3 confirmed + 1 pending)
    buyers_data = [
        ("Retailer A", "retailer", "Patna", 25.61, 85.12, 200.0, "confirmed"),
        ("Restaurant B", "restaurant", "Patna", 25.61, 85.14, 150.0, "confirmed"),
        ("Wholesaler C", "wholesaler", "Fatuha", 25.51, 85.30, 400.0, "pending"),
        ("Processor D", "processor", "Bihta", 25.56, 84.87, 250.0, "confirmed"),
    ]
    for name, btype, city, lat, lng, qty, status in buyers_data:
        b = client.post(
            "/api/v1/buyers",
            headers=_hdr(tok),
            json={
                "name": name,
                "buyer_type": btype,
                "city": city,
                "latitude": lat,
                "longitude": lng,
            },
        ).json()
        order = client.post(
            f"/api/v1/buyers/{b['id']}/orders",
            headers=_hdr(tok),
            json={
                "product_id": prod["id"],
                "requested_qty_kg": qty,
                "offered_price_per_kg_inr": 22.0,
                "commitment_status": status,
            },
        )
        assert order.status_code == 201, order.text

    full_match = client.post(
        "/api/v1/buyers/match",
        headers=_hdr(tok),
        json={
            "origin_lat": 25.60,
            "origin_lng": 85.14,
            "product_id": prod["id"],
            "quantity_kg": 1000.0,
            "max_radius_km": 60.0,
        },
    )
    assert full_match.status_code == 200
    body = full_match.json()
    assert body["total_matched_kg"] == 1000.0
    assert body["unmatched_kg"] == 0.0
    assert body["coverage_pct"] == 100.0
    # Confirmed buyers must be prioritized before pending Wholesaler C
    assert [a["commitment_status"] for a in body["allocations"]] == [
        "confirmed",
        "confirmed",
        "confirmed",
        "pending",
    ]

    # When surplus exceeds real demand, API MUST report honest unmatched_kg
    shortfall = client.post(
        "/api/v1/buyers/match",
        headers=_hdr(tok),
        json={
            "origin_lat": 25.60,
            "origin_lng": 85.14,
            "product_id": prod["id"],
            "quantity_kg": 1400.0,
            "max_radius_km": 60.0,
        },
    ).json()
    assert shortfall["total_matched_kg"] == 1000.0
    assert shortfall["unmatched_kg"] == 400.0


def test_routes_compare_and_weather_endpoints(client: TestClient) -> None:
    org = _register(client, "geo-api", "geo@org.example.com")
    tok = org["tokens"]["access_token"]

    routes = client.post(
        "/api/v1/routes/compare",
        headers=_hdr(tok),
        json={
            "origin_lat": 25.6892,
            "origin_lng": 85.1489,
            "dest_lat": 25.5941,
            "dest_lng": 85.1376,
            "congestion_delay_minutes": 180,
        },
    )
    assert routes.status_code == 200
    assert routes.json()["recommended_route_id"] == "route-bypass"

    weather = client.get("/api/v1/weather?lat=25.6&lng=85.15", headers=_hdr(tok))
    assert weather.status_code == 200
    assert weather.json()["source"] == "synthetic_fixture"
