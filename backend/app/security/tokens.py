"""JWT access and refresh token creation and verification."""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Literal

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError

from app.core.config import get_settings
from app.core.exceptions import UnauthorizedError

TokenType = Literal["access", "refresh"]


def _build_token(
    *,
    subject: str,
    organization_id: str,
    role: str,
    token_type: TokenType,
    expires_delta: timedelta,
) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": subject,
        "org": organization_id,
        "role": role,
        "type": token_type,
        "jti": str(uuid.uuid4()),
        "iat": now,
        "exp": now + expires_delta,
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_access_token(*, user_id: str, organization_id: str, role: str) -> str:
    """Issue a short-lived signed JWT access token."""
    settings = get_settings()
    return _build_token(
        subject=user_id,
        organization_id=organization_id,
        role=role,
        token_type="access",
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )


def create_refresh_token(*, user_id: str, organization_id: str, role: str) -> str:
    """Issue a signed JWT refresh token used only to obtain new token pairs."""
    settings = get_settings()
    return _build_token(
        subject=user_id,
        organization_id=organization_id,
        role=role,
        token_type="refresh",
        expires_delta=timedelta(days=settings.refresh_token_expire_days),
    )


def decode_token(token: str, *, expected_type: TokenType) -> dict[str, Any]:
    """Validate signature, expiration, claims, and exact token type."""
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["sub", "org", "role", "type", "exp", "iat", "jti"]},
        )
    except ExpiredSignatureError as exc:
        raise UnauthorizedError("Token has expired.") from exc
    except InvalidTokenError as exc:
        raise UnauthorizedError("Invalid authentication token.") from exc

    if payload.get("type") != expected_type:
        raise UnauthorizedError(
            f"Invalid token type; expected '{expected_type}'.",
            details={"expected": expected_type},
        )
    return payload
