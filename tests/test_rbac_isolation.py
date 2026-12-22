"""Security tests verifying RBAC enforcement and strict org-level isolation."""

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


def _auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_cross_organization_access_denied(client: TestClient) -> None:
    org_a = _register(client, "org-alpha", "alpha@org.example.com")
    org_b = _register(client, "org-beta", "beta@org.example.com")

    token_a = org_a["tokens"]["access_token"]
    org_b_id = org_b["organization"]["id"]
    user_b_id = org_b["user"]["id"]

    assert (
        client.get(f"/api/v1/organizations/{org_b_id}", headers=_auth_header(token_a)).status_code
        == 403
    )
    assert (
        client.get(f"/api/v1/users/{user_b_id}", headers=_auth_header(token_a)).status_code == 403
    )
    assert (
        client.patch(
            f"/api/v1/users/{user_b_id}/role",
            headers=_auth_header(token_a),
            json={"role": "viewer"},
        ).status_code
        == 403
    )


def test_rbac_blocks_non_admin_user_management(client: TestClient) -> None:
    org_a = _register(client, "org-rbac", "admin@rbac.example.com")
    admin_headers = _auth_header(org_a["tokens"]["access_token"])

    created = client.post(
        "/api/v1/users",
        headers=admin_headers,
        json={
            "full_name": "Farmer One",
            "email": "farmer@rbac.example.com",
            "password": "FarmerPassword1",
            "role": "farmer",
        },
    )
    assert created.status_code == 201, created.text
    farmer_id = created.json()["id"]

    farmer_login = client.post(
        "/api/v1/auth/login",
        json={"email": "farmer@rbac.example.com", "password": "FarmerPassword1"},
    )
    farmer_headers = _auth_header(farmer_login.json()["tokens"]["access_token"])

    # Farmer cannot list or create users, cannot view admin profile, CAN view own profile
    assert client.get("/api/v1/users", headers=farmer_headers).status_code == 403
    assert (
        client.get(f"/api/v1/users/{org_a['user']['id']}", headers=farmer_headers).status_code
        == 403
    )
    assert client.get(f"/api/v1/users/{farmer_id}", headers=farmer_headers).status_code == 200


def test_sole_admin_demotion_and_self_deactivation_blocked(client: TestClient) -> None:
    org_a = _register(client, "org-lockout", "sole@lockout.example.com")
    admin_id = org_a["user"]["id"]
    admin_headers = _auth_header(org_a["tokens"]["access_token"])

    assert (
        client.patch(
            f"/api/v1/users/{admin_id}/role",
            headers=admin_headers,
            json={"role": "viewer"},
        ).status_code
        == 409
    )
    assert (
        client.patch(
            f"/api/v1/users/{admin_id}/status",
            headers=admin_headers,
            json={"is_active": False},
        ).status_code
        == 409
    )


def test_deactivated_user_cannot_access_or_login(client: TestClient) -> None:
    org_a = _register(client, "org-disable", "admin@disable.example.com")
    admin_headers = _auth_header(org_a["tokens"]["access_token"])

    viewer = client.post(
        "/api/v1/users",
        headers=admin_headers,
        json={
            "full_name": "Viewer User",
            "email": "viewer@disable.example.com",
            "password": "ViewerPassword1",
            "role": "viewer",
        },
    ).json()

    viewer_token = client.post(
        "/api/v1/auth/login",
        json={"email": "viewer@disable.example.com", "password": "ViewerPassword1"},
    ).json()["tokens"]["access_token"]

    disabled = client.patch(
        f"/api/v1/users/{viewer['id']}/status",
        headers=admin_headers,
        json={"is_active": False},
    )
    assert disabled.status_code == 200
    assert disabled.json()["is_active"] is False

    assert client.get("/api/v1/auth/me", headers=_auth_header(viewer_token)).status_code == 401
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": "viewer@disable.example.com", "password": "ViewerPassword1"},
        ).status_code
        == 401
    )
