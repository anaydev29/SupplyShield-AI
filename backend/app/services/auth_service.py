"""Authentication service handling registration, login, refresh, and passwords."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import ConflictError, DomainValidationError, UnauthorizedError
from app.db.enums import UserRole
from app.models.tenancy import Organization, User
from app.schemas.auth import (
    AuthSessionResponse,
    OrganizationSummary,
    RegisterRequest,
    TokenPairResponse,
    UserResponse,
)
from app.security.passwords import (
    hash_password,
    needs_rehash,
    validate_password_strength,
    verify_password,
)
from app.security.tokens import create_access_token, create_refresh_token, decode_token
from app.services.audit_service import record_audit_event


def _issue_token_pair(user: User) -> TokenPairResponse:
    settings = get_settings()
    return TokenPairResponse(
        access_token=create_access_token(
            user_id=user.id,
            organization_id=user.organization_id,
            role=user.role.value,
        ),
        refresh_token=create_refresh_token(
            user_id=user.id,
            organization_id=user.organization_id,
            role=user.role.value,
        ),
        expires_in_minutes=settings.access_token_expire_minutes,
    )


def register_organization_and_admin(db: Session, payload: RegisterRequest) -> AuthSessionResponse:
    """Create a new isolated organization and its initial OPS_ADMIN user."""
    validate_password_strength(payload.password)
    normalized_email = payload.email.lower()

    if db.scalar(select(Organization).where(Organization.slug == payload.organization_slug)):
        raise ConflictError(
            "An organization with this slug already exists.",
            details={"slug": payload.organization_slug},
        )
    if db.scalar(select(User).where(User.email == normalized_email)):
        raise ConflictError("An account with this email already exists.")

    org = Organization(
        name=payload.organization_name.strip(),
        slug=payload.organization_slug,
        region=payload.region.strip() if payload.region else None,
        is_active=True,
    )
    db.add(org)
    db.flush()

    user = User(
        organization_id=org.id,
        email=normalized_email,
        full_name=payload.full_name.strip(),
        hashed_password=hash_password(payload.password),
        role=UserRole.OPS_ADMIN,
        is_active=True,
    )
    db.add(user)
    db.flush()

    record_audit_event(
        db,
        organization_id=org.id,
        actor_user_id=user.id,
        action="auth.register",
        entity_type="organization",
        entity_id=org.id,
        payload={"slug": org.slug, "admin_email": user.email},
    )
    db.commit()
    db.refresh(org)
    db.refresh(user)

    return AuthSessionResponse(
        user=UserResponse.model_validate(user),
        organization=OrganizationSummary.model_validate(org),
        tokens=_issue_token_pair(user),
    )


def authenticate_user(db: Session, *, email: str, password: str) -> AuthSessionResponse:
    """Authenticate an active user and issue a fresh token pair."""
    normalized_email = email.lower()
    user = db.scalar(select(User).where(User.email == normalized_email))
    if user is None or not verify_password(password, user.hashed_password):
        if user is not None:
            record_audit_event(
                db,
                organization_id=user.organization_id,
                actor_user_id=user.id,
                action="auth.login_failed",
                entity_type="user",
                entity_id=user.id,
            )
            db.commit()
        raise UnauthorizedError("Invalid email or password.")

    if not user.is_active:
        raise UnauthorizedError("User account is disabled.")

    if needs_rehash(user.hashed_password):
        user.hashed_password = hash_password(password)

    org = db.scalar(select(Organization).where(Organization.id == user.organization_id))
    if org is None or not org.is_active:
        raise UnauthorizedError("Organization is inactive.")

    record_audit_event(
        db,
        organization_id=org.id,
        actor_user_id=user.id,
        action="auth.login",
        entity_type="user",
        entity_id=user.id,
    )
    db.commit()

    return AuthSessionResponse(
        user=UserResponse.model_validate(user),
        organization=OrganizationSummary.model_validate(org),
        tokens=_issue_token_pair(user),
    )


def refresh_session_tokens(db: Session, *, refresh_token: str) -> TokenPairResponse:
    """Rotate token pair from a verified refresh JWT."""
    payload = decode_token(refresh_token, expected_type="refresh")
    user = db.scalar(select(User).where(User.id == payload["sub"]))
    if user is None or not user.is_active or user.organization_id != payload["org"]:
        raise UnauthorizedError("Refresh token is no longer valid.")
    return _issue_token_pair(user)


def change_user_password(
    db: Session,
    *,
    user: User,
    current_password: str,
    new_password: str,
) -> None:
    """Verify current password, validate new password strength, and audit update."""
    if not verify_password(current_password, user.hashed_password):
        raise UnauthorizedError("Current password is incorrect.")
    if current_password == new_password:
        raise DomainValidationError("New password must differ from the current password.")
    validate_password_strength(new_password)

    user.hashed_password = hash_password(new_password)
    record_audit_event(
        db,
        organization_id=user.organization_id,
        actor_user_id=user.id,
        action="auth.password_changed",
        entity_type="user",
        entity_id=user.id,
    )
    db.commit()
