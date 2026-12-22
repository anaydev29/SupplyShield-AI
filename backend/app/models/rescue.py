"""Rescue cases, recommendations, human approvals, inspections, and alerts."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.enums import ApprovalDecision, RescueCaseStatus, RiskLevel
from app.db.mixins import DataSourceMixin, TenantMixin, TimestampMixin, UUIDPrimaryKeyMixin, utc_now
from app.db.types import JSONType, UUIDString


class RescueCase(UUIDPrimaryKeyMixin, TimestampMixin, TenantMixin, DataSourceMixin, Base):
    __tablename__ = "rescue_cases"

    case_code: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)
    shipment_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("shipments.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    trigger_reason: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[RescueCaseStatus] = mapped_column(
        Enum(RescueCaseStatus, name="rescue_case_status_enum", native_enum=False),
        default=RescueCaseStatus.OPEN,
        index=True,
        nullable=False,
    )
    langgraph_thread_id: Mapped[str | None] = mapped_column(String(120), nullable=True)


class RescueRecommendation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "rescue_recommendations"

    rescue_case_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("rescue_cases.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    option_type: Mapped[str] = mapped_column(String(60), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    estimated_cost_inr: Mapped[float | None] = mapped_column(Float, nullable=True)
    relative_risk: Mapped[RiskLevel] = mapped_column(
        Enum(RiskLevel, name="risk_level_enum", native_enum=False),
        nullable=False,
    )
    source_refs: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)


class Approval(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "approvals"

    rescue_case_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("rescue_cases.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    recommendation_id: Mapped[str | None] = mapped_column(
        UUIDString,
        ForeignKey("rescue_recommendations.id", ondelete="SET NULL"),
        nullable=True,
    )
    decided_by_user_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    decision: Mapped[ApprovalDecision] = mapped_column(
        Enum(ApprovalDecision, name="approval_decision_enum", native_enum=False),
        nullable=False,
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    decided_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )


class Inspection(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "inspections"

    rescue_case_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("rescue_cases.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    inspector_user_id: Mapped[str | None] = mapped_column(
        UUIDString,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    quantity_verified_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    quality_passed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    inspected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )


class Notification(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "notifications"

    rescue_case_id: Mapped[str | None] = mapped_column(
        UUIDString,
        ForeignKey("rescue_cases.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    channel: Mapped[str] = mapped_column(String(40), nullable=False)
    recipient: Mapped[str] = mapped_column(String(255), nullable=False)
    subject: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="queued", nullable=False)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
