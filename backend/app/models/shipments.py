"""Shipment and shipment line-item models."""

from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.enums import ShipmentStatus
from app.db.mixins import DataSourceMixin, TenantMixin, TimestampMixin, UUIDPrimaryKeyMixin
from app.db.types import UUIDString


class Shipment(UUIDPrimaryKeyMixin, TimestampMixin, TenantMixin, DataSourceMixin, Base):
    __tablename__ = "shipments"

    shipment_code: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)
    vehicle_id: Mapped[str | None] = mapped_column(
        UUIDString,
        ForeignKey("vehicles.id", ondelete="SET NULL"),
        nullable=True,
    )
    origin_name: Mapped[str] = mapped_column(String(160), nullable=False)
    origin_lat: Mapped[float] = mapped_column(Float, nullable=False)
    origin_lng: Mapped[float] = mapped_column(Float, nullable=False)
    destination_name: Mapped[str] = mapped_column(String(160), nullable=False)
    destination_lat: Mapped[float] = mapped_column(Float, nullable=False)
    destination_lng: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[ShipmentStatus] = mapped_column(
        Enum(ShipmentStatus, name="shipment_status_enum", native_enum=False),
        default=ShipmentStatus.DRAFT,
        index=True,
        nullable=False,
    )
    dispatched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    eta_original: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    eta_current: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    items: Mapped[list["ShipmentItem"]] = relationship(
        back_populates="shipment",
        cascade="all, delete-orphan",
    )


class ShipmentItem(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "shipment_items"

    shipment_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("shipments.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    product_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
    )
    quantity_kg: Mapped[float] = mapped_column(Float, nullable=False)
    initial_grade: Mapped[str] = mapped_column(String(40), default="A", nullable=False)
    harvested_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    shipment: Mapped[Shipment] = relationship(back_populates="items")
