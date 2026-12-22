"""Domain exception hierarchy for predictable API error responses."""

from typing import Any


class SupplyShieldError(Exception):
    """Base application exception mapped to a structured HTTP response."""

    status_code: int = 500
    error_code: str = "internal_error"

    def __init__(
        self,
        message: str,
        *,
        details: dict[str, Any] | None = None,
        status_code: int | None = None,
        error_code: str | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}
        if status_code is not None:
            self.status_code = status_code
        if error_code is not None:
            self.error_code = error_code


class NotFoundError(SupplyShieldError):
    status_code = 404
    error_code = "not_found"


class ConflictError(SupplyShieldError):
    status_code = 409
    error_code = "conflict"


class ForbiddenError(SupplyShieldError):
    status_code = 403
    error_code = "forbidden"


class UnauthorizedError(SupplyShieldError):
    status_code = 401
    error_code = "unauthorized"


class DomainValidationError(SupplyShieldError):
    status_code = 422
    error_code = "validation_error"


class ApprovalRequiredError(SupplyShieldError):
    """Raised when an action attempts side effects without human approval."""

    status_code = 409
    error_code = "approval_required"
