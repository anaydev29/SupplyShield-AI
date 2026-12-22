"""Organization-scoped user management service."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.db.enums import UserRole
from app.models.tenancy import User
from app.schemas.users import CreateUserRequest
from app.security.passwords import hash_password, validate_password_strength
from app.security.rbac import assert_same_organization
from app.services.audit_service import record_audit_event


def list_org_users(db: Session, *, organization_id: str) -> list[User]:
    """Return all users belonging strictly to the caller's organization."""
    stmt = (
        select(User)
        .where(User.organization_id == organization_id)
        .order_by(User.created_at.asc())
    )
    return list(db.scalars(stmt).all())


def get_org_user_or_raise(db: Session, *, actor: User, target_user_id: str) -> User:
    """Load user and enforce strict organization isolation."""
    user = db.scalar(select(User).where(User.id == target_user_id))
    if user is None:
        raise NotFoundError("User not found.", details={"user_id": target_user_id})
    assert_same_organization(actor.organization_id, user.organization_id)
    if actor.role != UserRole.OPS_ADMIN and actor.id != user.id:
        raise ForbiddenError("Only ops_admin or the account owner may view this user.")
    return user


def create_org_user(db: Session, *, actor: User, payload: CreateUserRequest) -> User:
    """Provision a new user strictly within the admin's own organization."""
    validate_password_strength(payload.password)
    normalized_email = payload.email.lower()
    if db.scalar(select(User).where(User.email == normalized_email)):
        raise ConflictError("An account with this email already exists.")

    user = User(
        organization_id=actor.organization_id,
        email=normalized_email,
        full_name=payload.full_name.strip(),
        hashed_password=hash_password(payload.password),
        role=payload.role,
        is_active=True,
    )
    db.add(user)
    db.flush()

    record_audit_event(
        db,
        organization_id=actor.organization_id,
        actor_user_id=actor.id,
        action="user.created",
        entity_type="user",
        entity_id=user.id,
        payload={"email": user.email, "role": user.role.value},
    )
    db.commit()
    db.refresh(user)
    return user


def _count_active_admins(db: Session, *, organization_id: str) -> int:
    stmt = select(func.count(User.id)).where(
        User.organization_id == organization_id,
        User.role == UserRole.OPS_ADMIN,
        User.is_active.is_(True),
    )
    return int(db.scalar(stmt) or 0)


def update_user_role(
    db: Session,
    *,
    actor: User,
    target_user_id: str,
    new_role: UserRole,
) -> User:
    """Update a user's RBAC role within the same org while protecting sole admin."""
    user = get_org_user_or_raise(db, actor=actor, target_user_id=target_user_id)
    if (
        user.role == UserRole.OPS_ADMIN
        and new_role != UserRole.OPS_ADMIN
        and _count_active_admins(db, organization_id=actor.organization_id) <= 1
    ):
        raise ConflictError("Cannot demote the last active ops_admin in an organization.")

    previous_role = user.role
    user.role = new_role
    record_audit_event(
        db,
        organization_id=actor.organization_id,
        actor_user_id=actor.id,
        action="user.role_updated",
        entity_type="user",
        entity_id=user.id,
        payload={"from_role": previous_role.value, "to_role": new_role.value},
    )
    db.commit()
    db.refresh(user)
    return user


def update_user_status(
    db: Session,
    *,
    actor: User,
    target_user_id: str,
    is_active: bool,
) -> User:
    """Activate or deactivate a same-org user account (prevents self-lockout)."""
    user = get_org_user_or_raise(db, actor=actor, target_user_id=target_user_id)
    if user.id == actor.id and not is_active:
        raise ConflictError("You cannot deactivate your own account.")

    user.is_active = is_active
    record_audit_event(
        db,
        organization_id=actor.organization_id,
        actor_user_id=actor.id,
        action="user.status_updated",
        entity_type="user",
        entity_id=user.id,
        payload={"is_active": is_active},
    )
    db.commit()
    db.refresh(user)
    return user
