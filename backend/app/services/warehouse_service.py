"""Warehouse cold-storage CRUD and radius/capacity discovery service."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import DomainValidationError
from app.db.enums import TempZone
from app.db.mixins import utc_now
from app.models.tenancy import User
from app.models.warehouses import Warehouse, WarehouseCapacity
from app.schemas.matching import WarehouseCreateRequest, WarehouseMatchResult
from app.services.audit_service import record_audit_event
from integrations.geo import haversine_km


def list_org_warehouses(db: Session, *, organization_id: str) -> list[Warehouse]:
    stmt = (
        select(Warehouse)
        .where(Warehouse.organization_id == organization_id, Warehouse.is_active.is_(True))
        .order_by(Warehouse.name.asc())
    )
    return list(db.scalars(stmt).all())


def create_warehouse_with_capacity(
    db: Session,
    *,
    actor: User,
    payload: WarehouseCreateRequest,
) -> Warehouse:
    if payload.available_capacity_kg > payload.total_capacity_kg:
        raise DomainValidationError("available_capacity_kg cannot exceed total_capacity_kg.")

    wh = Warehouse(
        organization_id=actor.organization_id,
        name=payload.name.strip(),
        city=payload.city.strip(),
        latitude=payload.latitude,
        longitude=payload.longitude,
        temp_zone=payload.temp_zone,
        cost_per_kg_day_inr=payload.cost_per_kg_day_inr,
        is_active=True,
        data_source=payload.data_source,
    )
    db.add(wh)
    db.flush()

    db.add(
        WarehouseCapacity(
            warehouse_id=wh.id,
            total_capacity_kg=payload.total_capacity_kg,
            available_capacity_kg=payload.available_capacity_kg,
            verified_at=utc_now(),
            data_source=payload.data_source,
        )
    )
    record_audit_event(
        db,
        organization_id=actor.organization_id,
        actor_user_id=actor.id,
        action="warehouse.created",
        entity_type="warehouse",
        entity_id=wh.id,
        payload={"name": wh.name, "temp_zone": wh.temp_zone.value},
    )
    db.commit()
    db.refresh(wh)
    return wh


def find_nearby_warehouses(
    db: Session,
    *,
    organization_id: str,
    lat: float,
    lng: float,
    temp_zone: TempZone | None = None,
    min_capacity_kg: float = 0.0,
    radius_km: float = 50.0,
    storage_days: int = 1,
) -> list[WarehouseMatchResult]:
    """Return active, org-scoped warehouses meeting capacity, temp zone, and radius."""
    stmt = select(Warehouse).where(
        Warehouse.organization_id == organization_id,
        Warehouse.is_active.is_(True),
    )
    if temp_zone is not None:
        stmt = stmt.where(Warehouse.temp_zone == temp_zone)

    matches: list[WarehouseMatchResult] = []
    for wh in db.scalars(stmt).all():
        distance = haversine_km(lat, lng, wh.latitude, wh.longitude)
        if distance > radius_km:
            continue

        cap = db.scalar(
            select(WarehouseCapacity)
            .where(WarehouseCapacity.warehouse_id == wh.id)
            .order_by(WarehouseCapacity.verified_at.desc())
            .limit(1)
        )
        if cap is None or cap.available_capacity_kg < min_capacity_kg:
            continue

        est_cost = round(
            wh.cost_per_kg_day_inr * max(min_capacity_kg, 0.0) * max(1, storage_days),
            2,
        )
        matches.append(
            WarehouseMatchResult(
                warehouse_id=wh.id,
                name=wh.name,
                city=wh.city,
                latitude=wh.latitude,
                longitude=wh.longitude,
                temp_zone=wh.temp_zone,
                distance_km=distance,
                available_capacity_kg=cap.available_capacity_kg,
                total_capacity_kg=cap.total_capacity_kg,
                estimated_storage_cost_inr=est_cost,
                verified_at=cap.verified_at,
                data_source=cap.data_source,
            )
        )

    matches.sort(key=lambda m: (m.distance_km, m.estimated_storage_cost_inr))
    return matches
