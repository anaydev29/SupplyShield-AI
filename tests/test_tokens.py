"""Unit tests for JWT access/refresh token issuance and validation."""

from datetime import timedelta

import pytest

from app.core.exceptions import UnauthorizedError
from app.security.tokens import (
    _build_token,
    create_access_token,
    create_refresh_token,
    decode_token,
)


def test_access_and_refresh_roundtrip() -> None:
    access = create_access_token(user_id="u-1", organization_id="org-1", role="ops_admin")
    refresh = create_refresh_token(user_id="u-1", organization_id="org-1", role="ops_admin")

    acc_payload = decode_token(access, expected_type="access")
    ref_payload = decode_token(refresh, expected_type="refresh")

    assert acc_payload["sub"] == "u-1"
    assert acc_payload["org"] == "org-1"
    assert ref_payload["type"] == "refresh"
    assert acc_payload["jti"] != ref_payload["jti"]


def test_token_type_confusion_rejected() -> None:
    refresh = create_refresh_token(user_id="u-1", organization_id="org-1", role="ops_admin")
    with pytest.raises(UnauthorizedError):
        decode_token(refresh, expected_type="access")


def test_expired_and_tampered_tokens_rejected() -> None:
    expired = _build_token(
        subject="u-1",
        organization_id="org-1",
        role="ops_admin",
        token_type="access",
        expires_delta=timedelta(seconds=-5),
    )
    with pytest.raises(UnauthorizedError):
        decode_token(expired, expected_type="access")

    valid = create_access_token(user_id="u-1", organization_id="org-1", role="ops_admin")
    tampered = valid[:-2] + ("AA" if valid[-2:] != "AA" else "BB")
    with pytest.raises(UnauthorizedError):
        decode_token(tampered, expected_type="access")
