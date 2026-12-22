"""Pydantic schemas for rescue cases, recommendations, agent runs, and HITL approvals."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.db.enums import ApprovalDecision, DataSource, RescueCaseStatus, RiskLevel


class RescueCaseCreateRequest(BaseModel):
    case_code: str = Field(min_length=3, max_length=40, pattern=r"^[A-Z0-9-]+$")
    shipment_id: str
    trigger_reason: str = Field(min_length=4, max_length=200)
    data_source: DataSource = DataSource.SYNTHETIC_DEMO


class RescueRecommendationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    rescue_case_id: str
    rank: int
    option_type: str
    title: str
    summary: str
    estimated_cost_inr: float | None
    relative_risk: RiskLevel
    source_refs: dict[str, Any]


class AgentRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    rescue_case_id: str | None
    agent_name: str
    llm_provider: str
    status: str
    latency_ms: int | None
    started_at: datetime


class ApprovalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    rescue_case_id: str
    recommendation_id: str | None
    decided_by_user_id: str
    decision: ApprovalDecision
    notes: str | None
    decided_at: datetime


class InspectionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    rescue_case_id: str
    inspector_user_id: str | None
    quantity_verified_kg: float | None
    quality_passed: bool
    notes: str | None
    inspected_at: datetime


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    rescue_case_id: str | None
    channel: str
    recipient: str
    subject: str
    status: str
    sent_at: datetime | None


class RescueCaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    organization_id: str
    case_code: str
    shipment_id: str
    trigger_reason: str
    status: RescueCaseStatus
    langgraph_thread_id: str | None
    data_source: DataSource
    created_at: datetime


class RescueCaseDetailResponse(RescueCaseResponse):
    recommendations: list[RescueRecommendationResponse] = Field(default_factory=list)
    agent_runs: list[AgentRunResponse] = Field(default_factory=list)
    approvals: list[ApprovalResponse] = Field(default_factory=list)
    inspections: list[InspectionResponse] = Field(default_factory=list)
    notifications: list[NotificationResponse] = Field(default_factory=list)


class RunAgentResponse(BaseModel):
    rescue_case_id: str
    status: RescueCaseStatus
    thread_id: str
    paused_for_approval: bool
    risk_score: float
    narrative_summary: str
    grounding_passed: bool
    recommendations: list[RescueRecommendationResponse]


class ApprovalActionRequest(BaseModel):
    decision: ApprovalDecision
    recommendation_id: str | None = None
    notes: str | None = Field(default=None, max_length=500)


class VerifyOutcomeRequest(BaseModel):
    quantity_verified_kg: float = Field(ge=0.0)
    quality_passed: bool
    notes: str | None = Field(default=None, max_length=500)
