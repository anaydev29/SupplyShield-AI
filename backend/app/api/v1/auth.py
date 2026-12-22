"""Authentication endpoints: register, login, refresh, profile, password."""

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.models.tenancy import Organization, User
from app.schemas.auth import (
    AuthSessionResponse,
    ChangePasswordRequest,
    LoginRequest,
    OrganizationSummary,
    RefreshRequest,
    RegisterRequest,
    TokenPairResponse,
    UserResponse,
)
from app.security.dependencies import get_current_user
from app.services.auth_service import (
    authenticate_user,
    change_user_password,
    refresh_session_tokens,
    register_organization_and_admin,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=AuthSessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new organization and its initial ops_admin user",
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> AuthSessionResponse:
    return register_organization_and_admin(db, payload)


@router.post(
    "/login",
    response_model=AuthSessionResponse,
    summary="Authenticate user and issue JWT access + refresh tokens",
)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthSessionResponse:
    return authenticate_user(db, email=payload.email, password=payload.password)


@router.post(
    "/refresh",
    response_model=TokenPairResponse,
    summary="Exchange a valid refresh token for a new token pair",
)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)) -> TokenPairResponse:
    return refresh_session_tokens(db, refresh_token=payload.refresh_token)


@router.get("/me", response_model=dict, summary="Return authenticated user and organization")
def get_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    org = db.scalar(select(Organization).where(Organization.id == current_user.organization_id))
    if org is None:
        raise NotFoundError("Organization not found.")
    return {
        "user": UserResponse.model_validate(current_user),
        "organization": OrganizationSummary.model_validate(org),
    }


@router.post("/change-password", summary="Update password for the authenticated user")
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    change_user_password(
        db,
        user=current_user,
        current_password=payload.current_password,
        new_password=payload.new_password,
    )
    return {"status": "password_updated"}
