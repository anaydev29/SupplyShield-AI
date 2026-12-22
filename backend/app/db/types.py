"""Portable SQLAlchemy column types for PostgreSQL and SQLite."""

from sqlalchemy import JSON, String
from sqlalchemy.dialects.postgresql import JSONB

# Uses native JSONB on PostgreSQL and JSON on SQLite for local tests.
JSONType = JSON().with_variant(JSONB(), "postgresql")

# Stores canonical hyphenated UUID strings portably across dialects.
UUIDString = String(36)
