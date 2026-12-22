"""Reusable SQLAlchemy mixins for keys, timestamps, tenancy, and provenance."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.db.enums import DataSource
from app.db.types import UUIDString


def utc_now() -> datetime:
    """Return timezone-aware UTC timestamp compatible with Python 3.10+."""
    return datetime.now(timezone.utc)


class UUIDPrimaryKeyMixin:
    id: Mapped[str] = mapped_column(
        UUIDString,
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )


class TenantMixin:
    """Attach mandatory organization scoping for tenant isolation."""

    organization_id: Mapped[str] = mapped_column(
        UUIDString,
        ForeignKey("organizations.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )


class DataSourceMixin:
    """Explicitly tag whether a record is real or synthetic demo data."""

    data_source: Mapped[DataSource] = mapped_column(
        Enum(DataSource, name="data_source_enum", native_enum=False),
        default=DataSource.SYNTHETIC_DEMO,
        nullable=False,
    )
