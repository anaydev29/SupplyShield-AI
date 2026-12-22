"""Unit tests for Argon2id password hashing and strength rules."""

import pytest

from app.core.exceptions import DomainValidationError
from app.security.passwords import hash_password, validate_password_strength, verify_password


def test_hash_and_verify_argon2id() -> None:
    hashed = hash_password("StrongPass123")
    assert hashed.startswith("$argon2id$")
    assert verify_password("StrongPass123", hashed) is True
    assert verify_password("WrongPass123", hashed) is False


def test_verify_rejects_malformed_or_placeholder_hashes() -> None:
    assert verify_password("anything", "DEMO_NOT_FOR_LOGIN") is False
    assert verify_password("anything", "") is False


@pytest.mark.parametrize("weak", ["short1", "onlyletters", "12345678"])
def test_validate_password_strength_rejects_weak(weak: str) -> None:
    with pytest.raises(DomainValidationError):
        validate_password_strength(weak)
