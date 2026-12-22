"""Organization endpoints enforcing strict tenant isolation."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.models.tenancy import Organization, User
from app.schemas.auth import OrganizationSummary
from app.security.dependencies import get_current_user
from app.security.rbac import assert_same_organization

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.get("/current", response_model=OrganizationSummary, summary="Get caller's organization")
def get_current_organization(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrganizationSummary:
    org = db.scalar(select(Organization).where(Organization.id == current_user.organization_id))
    if org is None:
        raise NotFoundError("Organization not found.")
    return OrganizationSummary.model_validate(org)


@router.get(
    "/{organization_id}",
    response_model=OrganizationSummary,
    summary="Get organization by ID (strictly restricted to caller's org)",
)
def get_organization_by_id(
    organization_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrganizationSummary:
    assert_same_organization(current_user.organization_id, organization_id)
    org = db.scalar(select(Organization).where(Organization.id == organization_id))
    if org is None:
        raise NotFoundError("Organization not found.")
    return OrganizationSummary.model_validate(org)
