"""Role-based access control matrix and organization-isolation helpers."""

from collections.abc import Iterable

from app.core.exceptions import ForbiddenError
from app.db.enums import UserRole

# Explicit role groups aligned with docs/ARCHITECTURE.md & security policy.
APPROVAL_ROLES: frozenset[UserRole] = frozenset({UserRole.OPS_ADMIN})
ADMIN_ROLES: frozenset[UserRole] = frozenset({UserRole.OPS_ADMIN})
SHIPMENT_WRITE_ROLES: frozenset[UserRole] = frozenset(
    {UserRole.OPS_ADMIN, UserRole.FARMER}
)
TELEMETRY_WRITE_ROLES: frozenset[UserRole] = frozenset(
    {UserRole.OPS_ADMIN, UserRole.TRANSPORTER}
)
CAPACITY_WRITE_ROLES: frozenset[UserRole] = frozenset(
    {UserRole.OPS_ADMIN, UserRole.WAREHOUSE_MANAGER}
)
ORDER_WRITE_ROLES: frozenset[UserRole] = frozenset({UserRole.OPS_ADMIN, UserRole.BUYER})


def assert_role_allowed(user_role: UserRole, allowed_roles: Iterable[UserRole]) -> None:
    """Raise ForbiddenError if caller role is outside the permitted set."""
    allowed_set = set(allowed_roles)
    if user_role not in allowed_set:
        raise ForbiddenError(
            "You do not have permission to perform this action.",
            details={
                "role": user_role.value,
                "required_roles": sorted(r.value for r in allowed_set),
            },
        )


def assert_same_organization(actor_org_id: str, target_org_id: str) -> None:
    """Enforce strict tenant boundary across organizations."""
    if actor_org_id != target_org_id:
        raise ForbiddenError(
            "Cross-organization access is denied.",
            details={"reason": "organization_mismatch"},
        )
