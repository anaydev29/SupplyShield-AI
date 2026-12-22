"""Argon2id password hashing and strength validation helpers."""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from app.core.exceptions import DomainValidationError

_hasher = PasswordHasher()

MIN_PASSWORD_LENGTH = 8


def validate_password_strength(password: str) -> None:
    """Enforce baseline password complexity rules."""
    if len(password) < MIN_PASSWORD_LENGTH:
        raise DomainValidationError(
            f"Password must be at least {MIN_PASSWORD_LENGTH} characters long.",
            details={"min_length": MIN_PASSWORD_LENGTH},
        )
    has_letter = any(ch.isalpha() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    if not (has_letter and has_digit):
        raise DomainValidationError(
            "Password must contain at least one letter and one number.",
        )


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using Argon2id."""
    return _hasher.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against an Argon2id hash in constant time."""
    if not hashed_password or not hashed_password.startswith("$argon2"):
        return False
    try:
        return _hasher.verify(hashed_password, plain_password)
    except (VerifyMismatchError, InvalidHashError):
        return False


def needs_rehash(hashed_password: str) -> bool:
    """Return True when stored hash parameters should be upgraded."""
    if not hashed_password.startswith("$argon2"):
        return True
    return _hasher.check_needs_rehash(hashed_password)
