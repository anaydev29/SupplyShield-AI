"""Export all ORM models so Alembic metadata discovers every table."""

from app.models.audit import AgentRun, AgentToolCall, AuditLog
from app.models.buyers import Buyer, PurchaseOrder
from app.models.catalog import Product, Vehicle
from app.models.rescue import Approval, Inspection, Notification, RescueCase, RescueRecommendation
from app.models.shipments import Shipment, ShipmentItem
from app.models.telemetry import GpsEvent, SensorReading, SpoilagePrediction
from app.models.tenancy import Organization, User
from app.models.warehouses import InventoryItem, Warehouse, WarehouseCapacity

__all__ = [
    "Organization",
    "User",
    "Product",
    "Vehicle",
    "Shipment",
    "ShipmentItem",
    "GpsEvent",
    "SensorReading",
    "SpoilagePrediction",
    "Warehouse",
    "WarehouseCapacity",
    "InventoryItem",
    "Buyer",
    "PurchaseOrder",
    "RescueCase",
    "RescueRecommendation",
    "Approval",
    "Inspection",
    "Notification",
    "AgentRun",
    "AgentToolCall",
    "AuditLog",
]
