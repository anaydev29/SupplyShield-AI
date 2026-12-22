"""Rescue case orchestration service bridging PostgreSQL/SQLite and LangGraph."""

import uuid
from datetime import timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from agents.graph import build_rescue_graph
from app.core.config import get_settings
from app.core.exceptions import ConflictError, NotFoundError
from app.db.enums import RescueCaseStatus, RiskLevel
from app.db.mixins import utc_now
from app.models.audit import AgentRun
from app.models.catalog import Product
from app.models.rescue import (
    Approval,
    Inspection,
    Notification,
    RescueCase,
    RescueRecommendation,
)
from app.models.telemetry import GpsEvent, SensorReading
from app.models.tenancy import User
from app.schemas.matching import BuyerMatchRequest
from app.schemas.rescue import (
    AgentRunResponse,
    ApprovalResponse,
    InspectionResponse,
    NotificationResponse,
    RescueCaseCreateRequest,
    RescueCaseDetailResponse,
    RescueCaseResponse,
    RescueRecommendationResponse,
    RunAgentResponse,
)
from app.security.rbac import assert_same_organization
from app.services.anomaly_detector import compute_delay_minutes
from app.services.audit_service import record_audit_event
from app.services.buyer_service import match_split_buyers
from app.services.shipment_service import _load_shipment_or_raise
from app.services.warehouse_service import find_nearby_warehouses
from integrations.routing import RoutingAdapter
from ml.schema import resolve_product_profile

# Shared compiled graph with checkpointer for pause/resume within process lifetime.
# Stage 11 swaps MemorySaver for PostgresSaver when running against Postgres.
_rescue_graph = build_rescue_graph()


def _load_case_or_raise(db: Session, *, actor: User, case_id: str) -> RescueCase:
    case = db.scalar(select(RescueCase).where(RescueCase.id == case_id))
    if case is None:
        raise NotFoundError("Rescue case not found.", details={"rescue_case_id": case_id})
    assert_same_organization(actor.organization_id, case.organization_id)
    return case


def list_org_rescue_cases(db: Session, *, organization_id: str) -> list[RescueCase]:
    stmt = (
        select(RescueCase)
        .where(RescueCase.organization_id == organization_id)
        .order_by(RescueCase.created_at.desc())
    )
    return list(db.scalars(stmt).all())


def create_rescue_case(
    db: Session,
    *,
    actor: User,
    payload: RescueCaseCreateRequest,
) -> RescueCase:
    if db.scalar(select(RescueCase).where(RescueCase.case_code == payload.case_code)):
        raise ConflictError("A rescue case with this code already exists.")

    shipment = _load_shipment_or_raise(db, actor=actor, shipment_id=payload.shipment_id)
    case = RescueCase(
        organization_id=actor.organization_id,
        case_code=payload.case_code,
        shipment_id=shipment.id,
        trigger_reason=payload.trigger_reason.strip(),
        status=RescueCaseStatus.OPEN,
        data_source=payload.data_source,
    )
    db.add(case)
    db.flush()
    record_audit_event(
        db,
        organization_id=actor.organization_id,
        actor_user_id=actor.id,
        action="rescue_case.created",
        entity_type="rescue_case",
        entity_id=case.id,
        payload={"case_code": case.case_code, "shipment_id": shipment.id},
    )
    db.commit()
    db.refresh(case)
    return case


def get_rescue_case_detail(
    db: Session,
    *,
    actor: User,
    case_id: str,
) -> RescueCaseDetailResponse:
    case = _load_case_or_raise(db, actor=actor, case_id=case_id)
    recs = list(
        db.scalars(
            select(RescueRecommendation)
            .where(RescueRecommendation.rescue_case_id == case.id)
            .order_by(RescueRecommendation.rank.asc())
        ).all()
    )
    runs = list(
        db.scalars(
            select(AgentRun)
            .where(AgentRun.rescue_case_id == case.id)
            .order_by(AgentRun.started_at.asc())
        ).all()
    )
    approvals = list(
        db.scalars(
            select(Approval)
            .where(Approval.rescue_case_id == case.id)
            .order_by(Approval.decided_at.desc())
        ).all()
    )
    inspections = list(
        db.scalars(
            select(Inspection)
            .where(Inspection.rescue_case_id == case.id)
            .order_by(Inspection.inspected_at.desc())
        ).all()
    )
    notifications = list(
        db.scalars(
            select(Notification)
            .where(Notification.rescue_case_id == case.id)
            .order_by(Notification.created_at.desc())
        ).all()
    )
    base = RescueCaseResponse.model_validate(case).model_dump()
    return RescueCaseDetailResponse(
        **base,
        recommendations=[RescueRecommendationResponse.model_validate(r) for r in recs],
        agent_runs=[AgentRunResponse.model_validate(r) for r in runs],
        approvals=[ApprovalResponse.model_validate(a) for a in approvals],
        inspections=[InspectionResponse.model_validate(i) for i in inspections],
        notifications=[NotificationResponse.model_validate(n) for n in notifications],
    )


def run_rescue_agent(
    db: Session,
    *,
    actor: User,
    case_id: str,
    risk_threshold: float = 50.0,
) -> RunAgentResponse:
    """Gather grounded DB facts, invoke LangGraph up to HITL interrupt, and persist traces."""
    settings = get_settings()
    case = _load_case_or_raise(db, actor=actor, case_id=case_id)
    shipment = _load_shipment_or_raise(db, actor=actor, shipment_id=case.shipment_id)
    now = utc_now()

    product_name = "Tomato"
    product_id = None
    temp_zone = None
    total_qty_kg = 0.0
    harvest_age_h = 12.0
    grade_letter = "A"
    if shipment.items:
        first_item = shipment.items[0]
        product_id = first_item.product_id
        total_qty_kg = sum(i.quantity_kg for i in shipment.items)
        grade_letter = first_item.initial_grade
        prod = db.scalar(select(Product).where(Product.id == first_item.product_id))
        if prod is not None:
            product_name = prod.name
            temp_zone = prod.temp_zone
        if first_item.harvested_at is not None:
            h_ts = (
                first_item.harvested_at
                if first_item.harvested_at.tzinfo
                else first_item.harvested_at.replace(tzinfo=timezone.utc)
            )
            harvest_age_h = max(0.0, (now - h_ts).total_seconds() / 3600.0)

    latest_gps = db.scalar(
        select(GpsEvent)
        .where(GpsEvent.shipment_id == shipment.id)
        .order_by(GpsEvent.recorded_at.desc())
        .limit(1)
    )
    curr_lat = latest_gps.latitude if latest_gps else shipment.origin_lat
    curr_lng = latest_gps.longitude if latest_gps else shipment.origin_lng

    readings = list(
        db.scalars(
            select(SensorReading)
            .where(SensorReading.shipment_id == shipment.id)
            .order_by(SensorReading.recorded_at.desc())
            .limit(48)
        ).all()
    )
    profile = resolve_product_profile(product_name)
    if readings:
        temp_mean = sum(r.temperature_c for r in readings) / len(readings)
        temp_max = max(r.temperature_c for r in readings)
        hum_vals = [r.humidity_pct for r in readings if r.humidity_pct is not None]
        hum_mean = sum(hum_vals) / len(hum_vals) if hum_vals else 85.0
        any_fault = any(r.reefer_fault for r in readings)
    else:
        temp_mean = (profile.temp_min_c + profile.temp_max_c) / 2.0
        temp_max = temp_mean
        hum_mean = 88.0
        any_fault = False

    delay_h = compute_delay_minutes(shipment.eta_original, shipment.eta_current) / 60.0
    travel_h = (
        max(
            0.0,
            (
                now
                - (
                    shipment.dispatched_at
                    if shipment.dispatched_at.tzinfo
                    else shipment.dispatched_at.replace(tzinfo=timezone.utc)
                )
            ).total_seconds()
            / 3600.0,
        )
        if shipment.dispatched_at
        else 4.0
    )

    warehouses = [
        w.model_dump(mode="json")
        for w in find_nearby_warehouses(
            db,
            organization_id=actor.organization_id,
            lat=curr_lat,
            lng=curr_lng,
            temp_zone=temp_zone,
            min_capacity_kg=min(total_qty_kg, 1000.0),
            radius_km=60.0,
            storage_days=1,
        )
    ]
    buyer_match = (
        match_split_buyers(
            db,
            organization_id=actor.organization_id,
            payload=BuyerMatchRequest(
                origin_lat=curr_lat,
                origin_lng=curr_lng,
                product_id=product_id,
                quantity_kg=max(total_qty_kg, 1.0),
                max_radius_km=60.0,
            ),
        ).model_dump(mode="json")
        if product_id
        else {"total_matched_kg": 0.0, "allocations": []}
    )
    route_options = RoutingAdapter(mode=settings.osrm_mode).compare_routes(
        origin_lat=curr_lat,
        origin_lng=curr_lng,
        dest_lat=shipment.destination_lat,
        dest_lng=shipment.destination_lng,
        congestion_delay_minutes=int(delay_h * 60),
    )

    thread_id = f"rc-{case.id}-{uuid.uuid4().hex[:8]}"
    config = {"configurable": {"thread_id": thread_id}}
    initial_state = {
        "rescue_case_id": case.id,
        "organization_id": actor.organization_id,
        "shipment_id": shipment.id,
        "shipment_code": shipment.shipment_code,
        "product_name": product_name,
        "quantity_kg": total_qty_kg,
        "data_source": shipment.data_source.value,
        "origin_lat": shipment.origin_lat,
        "origin_lng": shipment.origin_lng,
        "dest_lat": shipment.destination_lat,
        "dest_lng": shipment.destination_lng,
        "current_lat": curr_lat,
        "current_lng": curr_lng,
        "temp_mean_c": round(temp_mean, 2),
        "temp_max_c": round(temp_max, 2),
        "humidity_mean_pct": round(hum_mean, 2),
        "travel_hours": round(travel_h, 2),
        "delay_hours": round(delay_h, 2),
        "harvest_age_hours": round(harvest_age_h, 2),
        "reefer_fault": any_fault,
        "initial_grade": grade_letter,
        "risk_threshold": risk_threshold,
        "warehouse_options": warehouses,
        "buyer_match": buyer_match,
        "route_options": route_options,
        "llm_provider": settings.llm_provider,
        "trace": [],
    }

    final_state = _rescue_graph.invoke(initial_state, config=config)
    snapshot = _rescue_graph.get_state(config)
    paused = "human_approval" in tuple(snapshot.next or ())

    # Replace previous recommendations for clean re-runs
    for old in db.scalars(
        select(RescueRecommendation).where(RescueRecommendation.rescue_case_id == case.id)
    ).all():
        db.delete(old)
    db.flush()

    persisted_recs: list[RescueRecommendation] = []
    for opt in final_state.get("ranked_recommendations") or []:
        rec = RescueRecommendation(
            rescue_case_id=case.id,
            rank=int(opt["rank"]),
            option_type=opt["option_type"],
            title=opt["title"],
            summary=opt["summary"],
            estimated_cost_inr=opt.get("estimated_cost_inr"),
            relative_risk=RiskLevel(opt["relative_risk"]),
            source_refs=opt.get("source_refs") or {},
        )
        db.add(rec)
        persisted_recs.append(rec)

    for step in final_state.get("trace") or []:
        db.add(
            AgentRun(
                rescue_case_id=case.id,
                agent_name=step["agent_name"],
                llm_provider=str(final_state.get("llm_provider", "mock")),
                status=step["status"],
                latency_ms=step.get("latency_ms"),
                finished_at=utc_now(),
            )
        )

    case.langgraph_thread_id = thread_id
    if paused:
        case.status = RescueCaseStatus.AWAITING_APPROVAL
    elif final_state.get("case_outcome") == "escalated":
        case.status = RescueCaseStatus.ESCALATED
    else:
        case.status = RescueCaseStatus.CLOSED

    record_audit_event(
        db,
        organization_id=actor.organization_id,
        actor_user_id=actor.id,
        action="rescue_agent.executed",
        entity_type="rescue_case",
        entity_id=case.id,
        payload={
            "thread_id": thread_id,
            "paused_for_approval": paused,
            "risk_score": (final_state.get("spoilage_risk") or {}).get("risk_score", 0.0),
        },
    )
    db.commit()
    for rec in persisted_recs:
        db.refresh(rec)

    return RunAgentResponse(
        rescue_case_id=case.id,
        status=case.status,
        thread_id=thread_id,
        paused_for_approval=paused,
        risk_score=float((final_state.get("spoilage_risk") or {}).get("risk_score", 0.0)),
        narrative_summary=str(final_state.get("narrative_summary", "")),
        grounding_passed=bool((final_state.get("grounding_check") or {}).get("passed", True)),
        recommendations=[RescueRecommendationResponse.model_validate(r) for r in persisted_recs],
    )
