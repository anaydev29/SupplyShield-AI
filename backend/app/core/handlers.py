"""FastAPI exception handlers returning consistent error payloads."""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import SupplyShieldError
from app.core.logging import request_id_ctx

logger = logging.getLogger(__name__)


def _error_payload(code: str, message: str, details: dict | None = None) -> dict[str, object]:
    payload: dict[str, object] = {
        "error": {
            "code": code,
            "message": message,
            "details": details or {},
        },
        "request_id": request_id_ctx.get(),
    }
    return payload


def register_exception_handlers(app: FastAPI) -> None:
    """Attach domain and fallback exception handlers to the FastAPI app."""

    @app.exception_handler(SupplyShieldError)
    async def handle_domain_error(_request: Request, exc: SupplyShieldError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_payload(exc.error_code, exc.message, exc.details),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled server exception", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content=_error_payload(
                "internal_error",
                "An unexpected error occurred. Check logs with the request_id.",
            ),
        )
