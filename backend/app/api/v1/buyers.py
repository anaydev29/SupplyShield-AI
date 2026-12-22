"""Buyer profiles, purchase orders, and split-order redistribution endpoints."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.enums import UserRole
from app.db.session import get_db
from app.models.tenancy import User
from app.schemas.matching import (
    BuyerCreateRequest,
    BuyerMatchRequest,
    BuyerResponse,
    BuyerSplitMatchResponse,
    PurchaseOrderCreateRequest,
    PurchaseOrderResponse,
)
from app.security.dependencies import get_current_user, require_roles
from app.services.buyer_service import (
    create_buyer,
    create_purchase_order,
    list_org_buyers,
    match_split_buyers,
)

router = APIRouter(prefix="/buyers", tags=["buyers"])


@router.get("", response_model=list[BuyerResponse], summary="List caller org buyers")
def list_buyers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[BuyerResponse]:
    rows = list_org_buyers(db, organization_id=current_user.organization_id)
    return [BuyerResponse.model_validate(b) for b in rows]


@router.post(
    "",
    response_model=BuyerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a buyer inside caller organization",
)
def create_buyer_endpoint(
    payload: BuyerCreateRequest,
    current_user: User = Depends(require_roles(UserRole.OPS_ADMIN, UserRole.BUYER)),
    db: Session = Depends(get_db),
) -> BuyerResponse:
    buyer = create_buyer(db, actor=current_user, payload=payload)
    return BuyerResponse.model_validate(buyer)


@router.post(
    "/{buyer_id}/orders",
    response_model=PurchaseOrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a buyer purchase order for redistribution matching",
)
def create_order_endpoint(
    buyer_id: str,
    payload: PurchaseOrderCreateRequest,
    current_user: User = Depends(require_roles(UserRole.OPS_ADMIN, UserRole.BUYER)),
    db: Session = Depends(get_db),
) -> PurchaseOrderResponse:
    order = create_purchase_order(db, actor=current_user, buyer_id=buyer_id, payload=payload)
    return PurchaseOrderResponse.model_validate(order)


@router.post(
    "/match",
    response_model=BuyerSplitMatchResponse,
    summary="Compute grounded split-buyer allocation for surplus produce",
)
def match_buyers_endpoint(
    payload: BuyerMatchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BuyerSplitMatchResponse:
    return match_split_buyers(db, organization_id=current_user.organization_id, payload=payload)
