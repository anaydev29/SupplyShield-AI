"""Integration tests for RAG knowledge search and MCP catalog API endpoints."""

from fastapi.testclient import TestClient


def test_knowledge_and_mcp_endpoints_require_auth_and_respond(client: TestClient) -> None:
    assert client.get("/api/v1/knowledge/search?q=tomato").status_code == 401
    assert client.get("/api/v1/mcp/tools").status_code == 401

    reg = client.post(
        "/api/v1/auth/register",
        json={
            "organization_name": "Org Knowledge",
            "organization_slug": "org-knowledge",
            "full_name": "Admin",
            "email": "k@org.example.com",
            "password": "StrongPassword1",
        },
    )
    token = reg.json()["tokens"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    rag_resp = client.get(
        "/api/v1/knowledge/search?q=tomato%20temperature&product=tomato",
        headers=headers,
    )
    assert rag_resp.status_code == 200
    assert len(rag_resp.json()["results"]) >= 1
    assert "disclaimer" in rag_resp.json()

    mcp_resp = client.get("/api/v1/mcp/tools", headers=headers)
    assert mcp_resp.status_code == 200
    assert len(mcp_resp.json()["tools"]) == 6
    assert mcp_resp.json()["observability"]["enabled"] is False
