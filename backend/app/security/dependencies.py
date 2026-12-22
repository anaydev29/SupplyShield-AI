"""FastAPI dependencies for authentication, RBAC, and tenant isolation."""

from collections.abc import Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import UnauthorizedError
from app.db.enums import UserRole
from app.db.session import get_db
from app.models.tenancy import User
from app.security.rbac import assert_role_allowed
from app.security.tokens import decode_token

_bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Authenticate caller from Bearer JWT and load active user from database."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("Authentication credentials were not provided.")

    payload = decode_token(credentials.credentials, expected_type="access")
    user_id = payload["sub"]
    token_org_id = payload["org"]

    user = db.scalar(select(User).where(User.id == user_id))
    if user is None or not user.is_active:
        raise UnauthorizedError("User account is inactive or does not exist.")
    if user.organization_id != token_org_id:
        raise UnauthorizedError("Token organization context is no longer valid.")

    return user


def require_roles(*allowed_roles: UserRole) -> Callable[[User], User]:
    """Build a FastAPI dependency restricting an endpoint to given roles."""

    def _dependency(current_user: User = Depends(get_current_user)) -> User:
        assert_role_allowed(current_user.role, allowed_roles)
        return current_user

    return _dependency
