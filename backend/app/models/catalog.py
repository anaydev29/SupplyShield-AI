"""Product catalog and transport vehicle models."""

from sqlalchemy import Boolean, Enum, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.enums import TempZone
from app.db.mixins import DataSourceMixin, TenantMixin, TimestampMixin, UUIDPrimaryKeyMixin


class Product(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "products"

    name: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    temp_zone: Mapped[TempZone] = mapped_column(
        Enum(TempZone, name="temp_zone_enum", native_enum=False),
        nullable=False,
    )
    optimal_temp_min_c: Mapped[float] = mapped_column(Float, nullable=False)
    optimal_temp_max_c: Mapped[float] = mapped_column(Float, nullable=False)
    optimal_humidity_min_pct: Mapped[float] = mapped_column(Float, default=60.0, nullable=False)
    optimal_humidity_max_pct: Mapped[float] = mapped_column(Float, default=95.0, nullable=False)
    typical_shelf_life_hours: Mapped[int] = mapped_column(nullable=False)


class Vehicle(UUIDPrimaryKeyMixin, TimestampMixin, TenantMixin, DataSourceMixin, Base):
    __tablename__ = "vehicles"

    registration_no: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    vehicle_type: Mapped[str] = mapped_column(String(60), default="reefer_truck", nullable=False)
    capacity_kg: Mapped[float] = mapped_column(Float, nullable=False)
    has_refrigeration: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
