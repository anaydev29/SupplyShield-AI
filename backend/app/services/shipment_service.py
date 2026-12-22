"""Shipment CRUD, lifecycle transitions, and telemetry ingestion service."""

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import ConflictError, DomainValidationError, NotFoundError
from app.db.enums import ShipmentStatus
from app.db.mixins import utc_now
from app.models.catalog import Product
from app.models.shipments import Shipment, ShipmentItem
from app.models.telemetry import GpsEvent, SensorReading
from app.models.tenancy import User
from app.schemas.shipments import (
    GpsEventResponse,
    SensorReadingResponse,
    ShipmentCreateRequest,
    ShipmentDetailResponse,
    ShipmentResponse,
    TelemetryIngestRequest,
    TelemetryIngestResponse,
)
from app.security.rbac import assert_same_organization
from app.services.anomaly_detector import (
    ProductBand,
    compute_delay_minutes,
    evaluate_telemetry_anomalies,
)
from app.services.audit_service import record_audit_event
from app.services.shipment_fsm import validate_shipment_transition


def _load_shipment_or_raise(db: Session, *, actor: User, shipment_id: str) -> Shipment:
    stmt = (
        select(Shipment)
        .options(selectinload(Shipment.items))
        .where(Shipment.id == shipment_id)
    )
    shipment = db.scalar(stmt)
    if shipment is None:
        raise NotFoundError("Shipment not found.", details={"shipment_id": shipment_id})
    assert_same_organization(actor.organization_id, shipment.organization_id)
    return shipment


def list_org_shipments(
    db: Session,
    *,
    organization_id: str,
    status_filter: ShipmentStatus | None = None,
) -> list[Shipment]:
    stmt = (
        select(Shipment)
        .options(selectinload(Shipment.items))
        .where(Shipment.organization_id == organization_id)
        .order_by(Shipment.created_at.desc())
    )
    if status_filter is not None:
        stmt = stmt.where(Shipment.status == status_filter)
    return list(db.scalars(stmt).all())


def create_shipment(db: Session, *, actor: User, payload: ShipmentCreateRequest) -> Shipment:
    if db.scalar(select(Shipment).where(Shipment.shipment_code == payload.shipment_code)):
        raise ConflictError(
            "A shipment with this code already exists.",
            details={"shipment_code": payload.shipment_code},
        )

    for item in payload.items:
        if db.scalar(select(Product).where(Product.id == item.product_id)) is None:
            raise DomainValidationError(
                "Referenced product does not exist.",
                details={"product_id": item.product_id},
            )

    shipment = Shipment(
        organization_id=actor.organization_id,
        shipment_code=payload.shipment_code,
        vehicle_id=payload.vehicle_id,
        origin_name=payload.origin_name.strip(),
        origin_lat=payload.origin_lat,
        origin_lng=payload.origin_lng,
        destination_name=payload.destination_name.strip(),
        destination_lat=payload.destination_lat,
        destination_lng=payload.destination_lng,
        status=ShipmentStatus.DRAFT,
        eta_original=payload.eta_original,
        eta_current=payload.eta_original,
        data_source=payload.data_source,
    )
    db.add(shipment)
    db.flush()

    for item in payload.items:
        db.add(
            ShipmentItem(
                shipment_id=shipment.id,
                product_id=item.product_id,
                quantity_kg=item.quantity_kg,
                initial_grade=item.initial_grade,
                harvested_at=item.harvested_at,
            )
        )

    record_audit_event(
        db,
        organization_id=actor.organization_id,
        actor_user_id=actor.id,
        action="shipment.created",
        entity_type="shipment",
        entity_id=shipment.id,
        payload={"shipment_code": shipment.shipment_code, "item_count": len(payload.items)},
    )
    db.commit()
    return _load_shipment_or_raise(db, actor=actor, shipment_id=shipment.id)


def get_shipment_detail(
    db: Session,
    *,
    actor: User,
    shipment_id: str,
) -> ShipmentDetailResponse:
    shipment = _load_shipment_or_raise(db, actor=actor, shipment_id=shipment_id)
    latest_gps = db.scalar(
        select(GpsEvent)
        .where(GpsEvent.shipment_id == shipment.id)
        .order_by(GpsEvent.recorded_at.desc())
        .limit(1)
    )
    latest_sensor = db.scalar(
        select(SensorReading)
        .where(SensorReading.shipment_id == shipment.id)
        .order_by(SensorReading.recorded_at.desc())
        .limit(1)
    )
    base = ShipmentResponse.model_validate(shipment).model_dump()
    return ShipmentDetailResponse(
        **base,
        latest_gps=GpsEventResponse.model_validate(latest_gps) if latest_gps else None,
        latest_sensor=(
            SensorReadingResponse.model_validate(latest_sensor) if latest_sensor else None
        ),
    )


def update_shipment_status(
    db: Session,
    *,
    actor: User,
    shipment_id: str,
    target_status: ShipmentStatus,
    reason: str | None = None,
) -> Shipment:
    shipment = _load_shipment_or_raise(db, actor=actor, shipment_id=shipment_id)
    validate_shipment_transition(shipment.status, target_status)

    previous = shipment.status
    shipment.status = target_status
    if target_status == ShipmentStatus.DISPATCHED and shipment.dispatched_at is None:
        shipment.dispatched_at = utc_now()

    record_audit_event(
        db,
        organization_id=actor.organization_id,
        actor_user_id=actor.id,
        action="shipment.status_updated",
        entity_type="shipment",
        entity_id=shipment.id,
        payload={"from_status": previous.value, "to_status": target_status.value, "reason": reason},
    )
    db.commit()
    return _load_shipment_or_raise(db, actor=actor, shipment_id=shipment.id)


def ingest_shipment_telemetry(
    db: Session,
    *,
    actor: User,
    shipment_id: str,
    payload: TelemetryIngestRequest,
) -> TelemetryIngestResponse:
    shipment = _load_shipment_or_raise(db, actor=actor, shipment_id=shipment_id)
    recorded_at = payload.recorded_at or utc_now()

    gps = GpsEvent(
        shipment_id=shipment.id,
        latitude=payload.latitude,
        longitude=payload.longitude,
        speed_kmh=payload.speed_kmh,
        recorded_at=recorded_at,
        data_source=payload.data_source,
    )
    sensor = SensorReading(
        shipment_id=shipment.id,
        temperature_c=payload.temperature_c,
        humidity_pct=payload.humidity_pct,
        reefer_fault=payload.reefer_fault,
        recorded_at=recorded_at,
        data_source=payload.data_source,
    )
    db.add_all([gps, sensor])

    if payload.eta_current is not None:
        shipment.eta_current = payload.eta_current

    product_ids = [item.product_id for item in shipment.items]
    products = (
        list(db.scalars(select(Product).where(Product.id.in_(product_ids))).all())
        if product_ids
        else []
    )
    bands = [
        ProductBand(
            name=p.name,
            temp_min_c=p.optimal_temp_min_c,
            temp_max_c=p.optimal_temp_max_c,
            humidity_min_pct=p.optimal_humidity_min_pct,
            humidity_max_pct=p.optimal_humidity_max_pct,
        )
        for p in products
    ]
    delay_min = compute_delay_minutes(shipment.eta_original, shipment.eta_current)
    alerts = evaluate_telemetry_anomalies(
        temperature_c=payload.temperature_c,
        humidity_pct=payload.humidity_pct,
        reefer_fault=payload.reefer_fault,
        delay_minutes=delay_min,
        product_bands=bands,
    )

    if alerts and shipment.status not in {ShipmentStatus.DELIVERED, ShipmentStatus.CANCELLED}:
        severities = {a.severity for a in alerts}
        if "high" in severities:
            shipment.status = ShipmentStatus.AT_RISK
        elif shipment.status in {ShipmentStatus.IN_TRANSIT, ShipmentStatus.DISPATCHED}:
            shipment.status = ShipmentStatus.DELAYED if delay_min >= 60 else ShipmentStatus.AT_RISK

    db.commit()
    db.refresh(gps)
    db.refresh(sensor)
    db.refresh(shipment)

    return TelemetryIngestResponse(
        shipment_id=shipment.id,
        shipment_status=shipment.status,
        gps_event=GpsEventResponse.model_validate(gps),
        sensor_reading=SensorReadingResponse.model_validate(sensor),
        delay_minutes=delay_min,
        alerts=alerts,
    )


def get_telemetry_history(
    db: Session,
    *,
    actor: User,
    shipment_id: str,
    limit: int = 50,
) -> tuple[list[GpsEvent], list[SensorReading]]:
    shipment = _load_shipment_or_raise(db, actor=actor, shipment_id=shipment_id)
    gps_rows = list(
        db.scalars(
            select(GpsEvent)
            .where(GpsEvent.shipment_id == shipment.id)
            .order_by(GpsEvent.recorded_at.desc())
            .limit(limit)
        ).all()
    )
    sensor_rows = list(
        db.scalars(
            select(SensorReading)
            .where(SensorReading.shipment_id == shipment.id)
            .order_by(SensorReading.recorded_at.desc())
            .limit(limit)
        ).all()
    )
    return gps_rows, sensor_rows
