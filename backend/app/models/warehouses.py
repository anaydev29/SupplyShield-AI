"""Warehouse, cold-storage capacity, and inventory models."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.enums import TempZone
from app.db.mixins import DataSourceMixin, TenantMixin, TimestampMixin, UUIDPrimaryKeyMixin, utc_now
from app.db.types import UUIDString


class Warehouse(UUIDPrimaryKeyMixin, TimestampMixin, TenantMixin, DataSourceMixin, Base):
    __tablename__ = "warehouses"

    name: Mapped[str] = mapped_column(String(160), nullable=False)
    city: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    temp_zone: Mapped[TempZone] = mapped_column(
        Enum(TempZone, name="temp_zone_enum", native_enum=False),
        nullable=False,
    )
    cost_per_kg_day_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class WarehouseCapacity(UUIDPrimaryKeyMixin, DataSourceMixin, Base):
    __tablename__ = "warehouse_capacity"

    warehouse_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("warehouses.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    total_capacity_kg: Mapped[float] = mapped_column(Float, nullable=False)
    available_capacity_kg: Mapped[float] = mapped_column(Float, nullable=False)
    verified_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )


class InventoryItem(UUIDPrimaryKeyMixin, TimestampMixin, TenantMixin, DataSourceMixin, Base):
    __tablename__ = "inventory"

    warehouse_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("warehouses.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    product_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
    )
    quantity_kg: Mapped[float] = mapped_column(Float, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
