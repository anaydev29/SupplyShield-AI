"""Organization-scoped user management endpoints guarded by RBAC."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.enums import UserRole
from app.db.session import get_db
from app.models.tenancy import User
from app.schemas.auth import UserResponse
from app.schemas.users import CreateUserRequest, UpdateUserRoleRequest, UpdateUserStatusRequest
from app.security.dependencies import get_current_user, require_roles
from app.services.user_service import (
    create_org_user,
    get_org_user_or_raise,
    list_org_users,
    update_user_role,
    update_user_status,
)

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserResponse], summary="List users in caller's organization")
def list_users(
    current_user: User = Depends(require_roles(UserRole.OPS_ADMIN)),
    db: Session = Depends(get_db),
) -> list[UserResponse]:
    users = list_org_users(db, organization_id=current_user.organization_id)
    return [UserResponse.model_validate(u) for u in users]


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a user inside caller's organization",
)
def create_user(
    payload: CreateUserRequest,
    current_user: User = Depends(require_roles(UserRole.OPS_ADMIN)),
    db: Session = Depends(get_db),
) -> UserResponse:
    user = create_org_user(db, actor=current_user, payload=payload)
    return UserResponse.model_validate(user)


@router.get("/{user_id}", response_model=UserResponse, summary="Get a user inside caller's org")
def get_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    user = get_org_user_or_raise(db, actor=current_user, target_user_id=user_id)
    return UserResponse.model_validate(user)


@router.patch("/{user_id}/role", response_model=UserResponse, summary="Update a user's role")
def patch_user_role(
    user_id: str,
    payload: UpdateUserRoleRequest,
    current_user: User = Depends(require_roles(UserRole.OPS_ADMIN)),
    db: Session = Depends(get_db),
) -> UserResponse:
    user = update_user_role(db, actor=current_user, target_user_id=user_id, new_role=payload.role)
    return UserResponse.model_validate(user)


@router.patch("/{user_id}/status", response_model=UserResponse, summary="Activate/deactivate user")
def patch_user_status(
    user_id: str,
    payload: UpdateUserStatusRequest,
    current_user: User = Depends(require_roles(UserRole.OPS_ADMIN)),
    db: Session = Depends(get_db),
) -> UserResponse:
    user = update_user_status(
        db, actor=current_user, target_user_id=user_id, is_active=payload.is_active
    )
    return UserResponse.model_validate(user)
