"""Human-in-the-loop approval resume, notification dispatch, and verification service."""

import os

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, DomainValidationError
from app.db.enums import ApprovalDecision, RescueCaseStatus, ShipmentStatus
from app.db.mixins import utc_now
from app.models.rescue import Approval, Inspection, Notification, RescueRecommendation
from app.models.shipments import Shipment
from app.models.tenancy import User
from app.schemas.rescue import ApprovalActionRequest, VerifyOutcomeRequest
from app.services.audit_service import record_audit_event
from app.services.rescue_service import _load_case_or_raise, _rescue_graph
from app.services.shipment_fsm import ALLOWED_SHIPMENT_TRANSITIONS
from integrations.notifications import NotificationDispatcher


def _try_advance_shipment_status(shipment: Shipment | None, target: ShipmentStatus) -> None:
    if shipment is None:
        return
    allowed = ALLOWED_SHIPMENT_TRANSITIONS.get(shipment.status, frozenset())
    if target in allowed:
        shipment.status = target


def _resume_graph_if_paused(
    *,
    thread_id: str | None,
    decision: ApprovalDecision,
    selected_rank: int | None,
    approved_by_user_id: str,
) -> dict | None:
    if not thread_id:
        return None
    config = {"configurable": {"thread_id": thread_id}}
    snap = _rescue_graph.get_state(config)
    if "human_approval" not in tuple(snap.next or ()):
        return None
    graph_decision = "approved" if decision == ApprovalDecision.APPROVED else "rejected"
    _rescue_graph.update_state(
        config,
        {
            "approval_decision": graph_decision,
            "selected_option_rank": selected_rank,
            "approved_by_user_id": approved_by_user_id,
            "verification_passed": None,
        },
    )
    return _rescue_graph.invoke(None, config=config)


def decide_rescue_case(
    db: Session,
    *,
    actor: User,
    case_id: str,
    payload: ApprovalActionRequest,
) -> Approval:
    """Record authorized human decision, resume LangGraph checkpoint, and dispatch alerts."""
    case = _load_case_or_raise(db, actor=actor, case_id=case_id)
    if case.status != RescueCaseStatus.AWAITING_APPROVAL:
        raise ConflictError(
            "Rescue case is not awaiting human approval.",
            details={"status": case.status.value},
        )

    selected_rec: RescueRecommendation | None = None
    if payload.recommendation_id is not None:
        selected_rec = db.scalar(
            select(RescueRecommendation).where(
                RescueRecommendation.id == payload.recommendation_id,
                RescueRecommendation.rescue_case_id == case.id,
            )
        )
        if selected_rec is None:
            raise DomainValidationError("Recommendation does not belong to this rescue case.")
    elif payload.decision == ApprovalDecision.APPROVED:
        selected_rec = db.scalar(
            select(RescueRecommendation)
            .where(RescueRecommendation.rescue_case_id == case.id)
            .order_by(RescueRecommendation.rank.asc())
            .limit(1)
        )

    approval = Approval(
        rescue_case_id=case.id,
        recommendation_id=selected_rec.id if selected_rec else None,
        decided_by_user_id=actor.id,
        decision=payload.decision,
        notes=payload.notes,
    )
    db.add(approval)
    db.flush()

    shipment = db.scalar(select(Shipment).where(Shipment.id == case.shipment_id))

    if payload.decision == ApprovalDecision.APPROVED:
        _resume_graph_if_paused(
            thread_id=case.langgraph_thread_id,
            decision=payload.decision,
            selected_rank=selected_rec.rank if selected_rec else 1,
            approved_by_user_id=actor.id,
        )
        case.status = RescueCaseStatus.VERIFYING
        _try_advance_shipment_status(shipment, ShipmentStatus.RESCUED)

        channel = os.getenv("NOTIFICATION_CHANNEL", "dry_run")
        dispatcher = NotificationDispatcher(
            smtp_host=os.getenv("SMTP_HOST", "localhost"),
            smtp_port=int(os.getenv("SMTP_PORT", "1025")),
            smtp_from=os.getenv("SMTP_FROM", "alerts@supplyshield.local"),
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN") or None,
        )
        subject = f"[SupplyShield AI] Approved Rescue Plan — {case.case_code}"
        body = (
            f"Approved plan: {selected_rec.title if selected_rec else 'Manual plan'}\n"
            f"Approved by: {actor.email}\n"
            "Note: Execute only after verifying live partner availability."
        )
        recipients = (
            "transporter@supplyshield.example.com",
            "stakeholders@supplyshield.example.com",
        )
        for recipient in recipients:
            outcome = dispatcher.send(
                channel=channel,
                recipient=recipient,
                subject=subject,
                body=body,
            )
            db.add(
                Notification(
                    rescue_case_id=case.id,
                    channel=outcome["channel"],
                    recipient=recipient,
                    subject=subject,
                    status=outcome["status"],
                    sent_at=utc_now() if outcome["status"] in {"sent", "simulated"} else None,
                )
            )
    elif payload.decision == ApprovalDecision.REJECTED:
        _resume_graph_if_paused(
            thread_id=case.langgraph_thread_id,
            decision=payload.decision,
            selected_rank=None,
            approved_by_user_id=actor.id,
        )
        case.status = RescueCaseStatus.ESCALATED
    else:  # MODIFIED — send back for re-planning
        case.status = RescueCaseStatus.INVESTIGATING

    record_audit_event(
        db,
        organization_id=actor.organization_id,
        actor_user_id=actor.id,
        action=f"rescue_case.{payload.decision.value}",
        entity_type="rescue_case",
        entity_id=case.id,
        payload={
            "decision": payload.decision.value,
            "recommendation_id": selected_rec.id if selected_rec else None,
            "new_status": case.status.value,
        },
    )
    db.commit()
    db.refresh(approval)
    return approval


def verify_rescue_case(
    db: Session,
    *,
    actor: User,
    case_id: str,
    payload: VerifyOutcomeRequest,
) -> Inspection:
    """Record post-delivery inspection; close case ONLY if verification passed."""
    case = _load_case_or_raise(db, actor=actor, case_id=case_id)
    if case.status != RescueCaseStatus.VERIFYING:
        raise ConflictError(
            "Rescue case is not ready for delivery verification.",
            details={"status": case.status.value},
        )

    inspection = Inspection(
        rescue_case_id=case.id,
        inspector_user_id=actor.id,
        quantity_verified_kg=payload.quantity_verified_kg,
        quality_passed=payload.quality_passed,
        notes=payload.notes,
    )
    db.add(inspection)
    db.flush()

    shipment = db.scalar(select(Shipment).where(Shipment.id == case.shipment_id))
    if payload.quality_passed:
        case.status = RescueCaseStatus.CLOSED
        _try_advance_shipment_status(shipment, ShipmentStatus.DELIVERED)
    else:
        case.status = RescueCaseStatus.ESCALATED

    record_audit_event(
        db,
        organization_id=actor.organization_id,
        actor_user_id=actor.id,
        action="rescue_case.verified",
        entity_type="rescue_case",
        entity_id=case.id,
        payload={
            "quality_passed": payload.quality_passed,
            "quantity_verified_kg": payload.quantity_verified_kg,
            "new_status": case.status.value,
        },
    )
    db.commit()
    db.refresh(inspection)
    return inspection
