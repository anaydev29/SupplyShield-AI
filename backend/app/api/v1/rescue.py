"""Rescue case creation, inspection, and LangGraph agent execution endpoints."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.enums import UserRole
from app.db.session import get_db
from app.models.tenancy import User
from app.schemas.rescue import (
    ApprovalActionRequest,
    ApprovalResponse,
    InspectionResponse,
    RescueCaseCreateRequest,
    RescueCaseDetailResponse,
    RescueCaseResponse,
    RunAgentResponse,
    VerifyOutcomeRequest,
)
from app.security.dependencies import get_current_user, require_roles
from app.services.approval_service import decide_rescue_case, verify_rescue_case
from app.services.rescue_service import (
    create_rescue_case,
    get_rescue_case_detail,
    list_org_rescue_cases,
    run_rescue_agent,
)

router = APIRouter(prefix="/rescue-cases", tags=["rescue"])


@router.get("", response_model=list[RescueCaseResponse], summary="List caller org rescue cases")
def list_rescue_cases(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[RescueCaseResponse]:
    rows = list_org_rescue_cases(db, organization_id=current_user.organization_id)
    return [RescueCaseResponse.model_validate(c) for c in rows]


@router.post(
    "",
    response_model=RescueCaseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Open a new food rescue case for a shipment",
)
def create_rescue_case_endpoint(
    payload: RescueCaseCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RescueCaseResponse:
    case = create_rescue_case(db, actor=current_user, payload=payload)
    return RescueCaseResponse.model_validate(case)


@router.get(
    "/{case_id}",
    response_model=RescueCaseDetailResponse,
    summary="Get rescue case details, recommendations, approvals, and agent runs",
)
def get_rescue_case_endpoint(
    case_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RescueCaseDetailResponse:
    return get_rescue_case_detail(db, actor=current_user, case_id=case_id)


@router.post(
    "/{case_id}/run-agent",
    response_model=RunAgentResponse,
    summary="Run LangGraph multi-agent investigation up to HITL approval pause",
)
def run_agent_endpoint(
    case_id: str,
    risk_threshold: float = Query(default=50.0, ge=0.0, le=100.0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RunAgentResponse:
    return run_rescue_agent(
        db,
        actor=current_user,
        case_id=case_id,
        risk_threshold=risk_threshold,
    )


@router.post(
    "/{case_id}/approve",
    response_model=ApprovalResponse,
    summary="Approve, modify, or reject a rescue recommendation (ops_admin only)",
)
def approve_case_endpoint(
    case_id: str,
    payload: ApprovalActionRequest,
    current_user: User = Depends(require_roles(UserRole.OPS_ADMIN)),
    db: Session = Depends(get_db),
) -> ApprovalResponse:
    approval = decide_rescue_case(db, actor=current_user, case_id=case_id, payload=payload)
    return ApprovalResponse.model_validate(approval)


@router.post(
    "/{case_id}/verify",
    response_model=InspectionResponse,
    summary="Verify delivery outcome and close case only if quality check passed",
)
def verify_case_endpoint(
    case_id: str,
    payload: VerifyOutcomeRequest,
    current_user: User = Depends(
        require_roles(UserRole.OPS_ADMIN, UserRole.WAREHOUSE_MANAGER, UserRole.BUYER)
    ),
    db: Session = Depends(get_db),
) -> InspectionResponse:
    inspection = verify_rescue_case(db, actor=current_user, case_id=case_id, payload=payload)
    return InspectionResponse.model_validate(inspection)
