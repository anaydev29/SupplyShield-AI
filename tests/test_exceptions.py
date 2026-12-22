"""Tests for structured domain exception handlers."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.exceptions import ApprovalRequiredError, ForbiddenError, NotFoundError
from app.core.handlers import register_exception_handlers
from app.core.middleware import RequestContextMiddleware


def _build_error_app() -> FastAPI:
    app = FastAPI()
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)

    @app.get("/missing")
    def missing() -> None:
        raise NotFoundError("Shipment not found", details={"shipment_id": "SHP-999"})

    @app.get("/denied")
    def denied() -> None:
        raise ForbiddenError("Cross-organization access denied")

    @app.get("/approval")
    def approval() -> None:
        raise ApprovalRequiredError("Human approval required before dispatch")

    return app


def test_domain_error_json_shape() -> None:
    client = TestClient(_build_error_app())

    r1 = client.get("/missing")
    assert r1.status_code == 404
    body = r1.json()
    assert body["error"]["code"] == "not_found"
    assert body["error"]["details"] == {"shipment_id": "SHP-999"}
    assert body["request_id"] == r1.headers["X-Request-ID"]

    r2 = client.get("/denied")
    assert r2.status_code == 403
    assert r2.json()["error"]["code"] == "forbidden"

    r3 = client.get("/approval")
    assert r3.status_code == 409
    assert r3.json()["error"]["code"] == "approval_required"
