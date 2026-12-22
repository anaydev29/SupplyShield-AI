"""GPS telemetry, sensor readings, and spoilage risk prediction models."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.enums import RiskLevel
from app.db.mixins import DataSourceMixin, UUIDPrimaryKeyMixin, utc_now
from app.db.types import JSONType, UUIDString


class GpsEvent(UUIDPrimaryKeyMixin, DataSourceMixin, Base):
    __tablename__ = "gps_events"
    __table_args__ = (
        Index("ix_gps_events_shipment_recorded", "shipment_id", "recorded_at"),
    )

    shipment_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("shipments.id", ondelete="CASCADE"),
        nullable=False,
    )
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    speed_kmh: Mapped[float | None] = mapped_column(Float, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )


class SensorReading(UUIDPrimaryKeyMixin, DataSourceMixin, Base):
    __tablename__ = "sensor_readings"
    __table_args__ = (
        Index("ix_sensor_readings_shipment_recorded", "shipment_id", "recorded_at"),
    )

    shipment_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("shipments.id", ondelete="CASCADE"),
        nullable=False,
    )
    temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    humidity_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    reefer_fault: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )


class SpoilagePrediction(UUIDPrimaryKeyMixin, DataSourceMixin, Base):
    __tablename__ = "spoilage_predictions"
    __table_args__ = (
        Index("ix_spoilage_predictions_shipment_created", "shipment_id", "created_at"),
    )

    shipment_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("shipments.id", ondelete="CASCADE"),
        nullable=False,
    )
    risk_score: Mapped[float] = mapped_column(Float, nullable=False)
    risk_level: Mapped[RiskLevel] = mapped_column(
        Enum(RiskLevel, name="risk_level_enum", native_enum=False),
        nullable=False,
    )
    estimated_window_hours: Mapped[float | None] = mapped_column(Float, nullable=True)
    model_version: Mapped[str] = mapped_column(String(60), nullable=False)
    feature_contributions: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    # Explicit guardrail: ML quality-risk estimates NEVER guarantee microbiological food safety.
    is_safety_guarantee: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
