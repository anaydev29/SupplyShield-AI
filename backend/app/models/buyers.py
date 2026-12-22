"""Buyer profiles and purchase order models."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.enums import CommitmentStatus
from app.db.mixins import DataSourceMixin, TenantMixin, TimestampMixin, UUIDPrimaryKeyMixin
from app.db.types import UUIDString


class Buyer(UUIDPrimaryKeyMixin, TimestampMixin, TenantMixin, DataSourceMixin, Base):
    __tablename__ = "buyers"

    name: Mapped[str] = mapped_column(String(160), nullable=False)
    buyer_type: Mapped[str] = mapped_column(String(60), default="wholesaler", nullable=False)
    city: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class PurchaseOrder(UUIDPrimaryKeyMixin, TimestampMixin, TenantMixin, DataSourceMixin, Base):
    __tablename__ = "purchase_orders"

    buyer_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("buyers.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    product_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
    )
    requested_qty_kg: Mapped[float] = mapped_column(Float, nullable=False)
    offered_price_per_kg_inr: Mapped[float | None] = mapped_column(Float, nullable=True)
    commitment_status: Mapped[CommitmentStatus] = mapped_column(
        Enum(CommitmentStatus, name="commitment_status_enum", native_enum=False),
        default=CommitmentStatus.UNVERIFIED,
        nullable=False,
    )
    needed_by: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
