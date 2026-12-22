"""Integration tests for registration, login, refresh, profile, and password change."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.audit import AuditLog


def _register_org(client: TestClient, slug: str, email: str, password: str = "SecurePass123"):
    return client.post(
        "/api/v1/auth/register",
        json={
            "organization_name": f"Org {slug}",
            "organization_slug": slug,
            "region": "Bihar",
            "full_name": "Test Admin",
            "email": email,
            "password": password,
        },
    )


def test_register_login_refresh_me_flow(client: TestClient, db_session: Session) -> None:
    reg = _register_org(client, "vaishali-coop", "admin@vaishali.example.com")
    assert reg.status_code == 201, reg.text
    data = reg.json()
    assert data["user"]["role"] == "ops_admin"
    assert data["organization"]["slug"] == "vaishali-coop"

    access = data["tokens"]["access_token"]
    refresh = data["tokens"]["refresh_token"]

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access}"})
    assert me.status_code == 200
    assert me.json()["user"]["email"] == "admin@vaishali.example.com"

    # Refresh token must NOT work on access-protected endpoint
    bad_me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {refresh}"})
    assert bad_me.status_code == 401

    rotated = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert rotated.status_code == 200
    assert rotated.json()["access_token"] != ""

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "ADMIN@vaishali.example.com", "password": "SecurePass123"},
    )
    assert login.status_code == 200

    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@vaishali.example.com", "password": "WrongPassword1"},
    )
    assert bad_login.status_code == 401

    actions = [row.action for row in db_session.query(AuditLog).all()]
    assert "auth.register" in actions
    assert "auth.login" in actions
    assert "auth.login_failed" in actions


def test_duplicate_org_or_email_rejected(client: TestClient) -> None:
    assert _register_org(client, "dup-org", "one@dup.example.com").status_code == 201
    assert _register_org(client, "dup-org", "two@dup.example.com").status_code == 409
    assert _register_org(client, "other-org", "one@dup.example.com").status_code == 409


def test_change_password_updates_credentials(client: TestClient) -> None:
    reg = _register_org(client, "pw-org", "pw@org.example.com", password="OldPassword1")
    assert reg.status_code == 201, reg.text
    token = reg.json()["tokens"]["access_token"]

    changed = client.post(
        "/api/v1/auth/change-password",
        headers={"Authorization": f"Bearer {token}"},
        json={"current_password": "OldPassword1", "new_password": "NewPassword2"},
    )
    assert changed.status_code == 200

    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": "pw@org.example.com", "password": "OldPassword1"},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": "pw@org.example.com", "password": "NewPassword2"},
        ).status_code
        == 200
    )
