"""Buyer management and deterministic split-order redistribution matching."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import DomainValidationError, NotFoundError
from app.db.enums import CommitmentStatus
from app.models.buyers import Buyer, PurchaseOrder
from app.models.catalog import Product
from app.models.tenancy import User
from app.schemas.matching import (
    BuyerAllocationItem,
    BuyerCreateRequest,
    BuyerMatchRequest,
    BuyerSplitMatchResponse,
    PurchaseOrderCreateRequest,
)
from app.security.rbac import assert_same_organization
from app.services.audit_service import record_audit_event
from integrations.geo import haversine_km

_COMMITMENT_PRIORITY: dict[CommitmentStatus, int] = {
    CommitmentStatus.CONFIRMED: 0,
    CommitmentStatus.PENDING: 1,
    CommitmentStatus.UNVERIFIED: 2,
    CommitmentStatus.DECLINED: 99,
}


def list_org_buyers(db: Session, *, organization_id: str) -> list[Buyer]:
    stmt = (
        select(Buyer)
        .where(Buyer.organization_id == organization_id, Buyer.is_active.is_(True))
        .order_by(Buyer.name.asc())
    )
    return list(db.scalars(stmt).all())


def create_buyer(db: Session, *, actor: User, payload: BuyerCreateRequest) -> Buyer:
    buyer = Buyer(
        organization_id=actor.organization_id,
        name=payload.name.strip(),
        buyer_type=payload.buyer_type.strip(),
        city=payload.city.strip(),
        latitude=payload.latitude,
        longitude=payload.longitude,
        is_active=True,
        data_source=payload.data_source,
    )
    db.add(buyer)
    db.flush()
    record_audit_event(
        db,
        organization_id=actor.organization_id,
        actor_user_id=actor.id,
        action="buyer.created",
        entity_type="buyer",
        entity_id=buyer.id,
        payload={"name": buyer.name, "buyer_type": buyer.buyer_type},
    )
    db.commit()
    db.refresh(buyer)
    return buyer


def create_purchase_order(
    db: Session,
    *,
    actor: User,
    buyer_id: str,
    payload: PurchaseOrderCreateRequest,
) -> PurchaseOrder:
    buyer = db.scalar(select(Buyer).where(Buyer.id == buyer_id))
    if buyer is None:
        raise NotFoundError("Buyer not found.", details={"buyer_id": buyer_id})
    assert_same_organization(actor.organization_id, buyer.organization_id)

    if db.scalar(select(Product).where(Product.id == payload.product_id)) is None:
        raise DomainValidationError("Referenced product does not exist.")

    order = PurchaseOrder(
        organization_id=actor.organization_id,
        buyer_id=buyer.id,
        product_id=payload.product_id,
        requested_qty_kg=payload.requested_qty_kg,
        offered_price_per_kg_inr=payload.offered_price_per_kg_inr,
        commitment_status=payload.commitment_status,
        needed_by=payload.needed_by,
        data_source=payload.data_source,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


def match_split_buyers(
    db: Session,
    *,
    organization_id: str,
    payload: BuyerMatchRequest,
) -> BuyerSplitMatchResponse:
    """Allocate surplus quantity across grounded buyer orders without inventing demand."""
    allowed_statuses = [CommitmentStatus.CONFIRMED, CommitmentStatus.PENDING]
    if payload.include_unverified:
        allowed_statuses.append(CommitmentStatus.UNVERIFIED)

    stmt = (
        select(PurchaseOrder, Buyer)
        .join(Buyer, Buyer.id == PurchaseOrder.buyer_id)
        .where(
            PurchaseOrder.organization_id == organization_id,
            Buyer.organization_id == organization_id,
            Buyer.is_active.is_(True),
            PurchaseOrder.product_id == payload.product_id,
            PurchaseOrder.commitment_status.in_(allowed_statuses),
        )
    )

    candidates: list[tuple[int, float, float, PurchaseOrder, Buyer]] = []
    for order, buyer in db.execute(stmt).all():
        dist = haversine_km(payload.origin_lat, payload.origin_lng, buyer.latitude, buyer.longitude)
        if dist > payload.max_radius_km:
            continue
        priority = _COMMITMENT_PRIORITY.get(order.commitment_status, 99)
        price_sort = -(order.offered_price_per_kg_inr or 0.0)
        candidates.append((priority, dist, price_sort, order, buyer))

    candidates.sort(key=lambda item: (item[0], item[1], item[2]))

    remaining = payload.quantity_kg
    allocations: list[BuyerAllocationItem] = []
    for _prio, dist, _price_sort, order, buyer in candidates:
        if remaining <= 0.0:
            break
        alloc = round(min(remaining, order.requested_qty_kg), 2)
        if alloc <= 0.0:
            continue
        remaining = round(remaining - alloc, 2)
        allocations.append(
            BuyerAllocationItem(
                buyer_id=buyer.id,
                buyer_name=buyer.name,
                buyer_type=buyer.buyer_type,
                city=buyer.city,
                purchase_order_id=order.id,
                allocated_qty_kg=alloc,
                distance_km=dist,
                offered_price_per_kg_inr=order.offered_price_per_kg_inr,
                commitment_status=order.commitment_status,
                data_source=order.data_source,
            )
        )

    matched = round(sum(a.allocated_qty_kg for a in allocations), 2)
    unmatched = round(max(0.0, payload.quantity_kg - matched), 2)
    coverage = round((matched / payload.quantity_kg) * 100.0, 1) if payload.quantity_kg > 0 else 0.0

    return BuyerSplitMatchResponse(
        requested_qty_kg=payload.quantity_kg,
        total_matched_kg=matched,
        unmatched_kg=unmatched,
        coverage_pct=coverage,
        allocations=allocations,
        notice=(
            "Allocations reflect recorded purchase orders only. "
            "Pending/unverified matches require partner confirmation and human approval."
        ),
    )
