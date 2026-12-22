"""Reusable domain enums shared across ORM models and schemas."""

import enum


class UserRole(str, enum.Enum):
    FARMER = "farmer"
    TRANSPORTER = "transporter"
    WAREHOUSE_MANAGER = "warehouse_manager"
    BUYER = "buyer"
    OPS_ADMIN = "ops_admin"
    VIEWER = "viewer"


class DataSource(str, enum.Enum):
    REAL_PARTNER = "real_partner"
    REAL_API = "real_api"
    IOT_DEVICE = "iot_device"
    SYNTHETIC_DEMO = "synthetic_demo"


class ShipmentStatus(str, enum.Enum):
    DRAFT = "draft"
    DISPATCHED = "dispatched"
    IN_TRANSIT = "in_transit"
    DELAYED = "delayed"
    AT_RISK = "at_risk"
    RESCUED = "rescued"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class RiskLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TempZone(str, enum.Enum):
    AMBIENT = "ambient"
    COOL = "cool"           # ~8-15 C (e.g., tomatoes, potatoes)
    CHILLED = "chilled"     # ~0-5 C (e.g., leafy greens, dairy)
    FROZEN = "frozen"       # <= -18 C


class CommitmentStatus(str, enum.Enum):
    UNVERIFIED = "unverified"
    PENDING = "pending"
    CONFIRMED = "confirmed"
    DECLINED = "declined"


class RescueCaseStatus(str, enum.Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    EXECUTING = "executing"
    VERIFYING = "verifying"
    CLOSED = "closed"
    ESCALATED = "escalated"


class ApprovalDecision(str, enum.Enum):
    APPROVED = "approved"
    MODIFIED = "modified"
    REJECTED = "rejected"
