"""Explicit finite state machine validating shipment lifecycle transitions."""

from app.core.exceptions import DomainValidationError
from app.db.enums import ShipmentStatus

ALLOWED_SHIPMENT_TRANSITIONS: dict[ShipmentStatus, frozenset[ShipmentStatus]] = {
    ShipmentStatus.DRAFT: frozenset({ShipmentStatus.DISPATCHED, ShipmentStatus.CANCELLED}),
    ShipmentStatus.DISPATCHED: frozenset(
        {ShipmentStatus.IN_TRANSIT, ShipmentStatus.DELAYED, ShipmentStatus.CANCELLED}
    ),
    ShipmentStatus.IN_TRANSIT: frozenset(
        {
            ShipmentStatus.DELAYED,
            ShipmentStatus.AT_RISK,
            ShipmentStatus.DELIVERED,
            ShipmentStatus.CANCELLED,
        }
    ),
    ShipmentStatus.DELAYED: frozenset(
        {
            ShipmentStatus.IN_TRANSIT,
            ShipmentStatus.AT_RISK,
            ShipmentStatus.RESCUED,
            ShipmentStatus.DELIVERED,
            ShipmentStatus.CANCELLED,
        }
    ),
    ShipmentStatus.AT_RISK: frozenset(
        {
            ShipmentStatus.IN_TRANSIT,
            ShipmentStatus.DELAYED,
            ShipmentStatus.RESCUED,
            ShipmentStatus.DELIVERED,
            ShipmentStatus.CANCELLED,
        }
    ),
    ShipmentStatus.RESCUED: frozenset(
        {ShipmentStatus.IN_TRANSIT, ShipmentStatus.DELIVERED, ShipmentStatus.CANCELLED}
    ),
    ShipmentStatus.DELIVERED: frozenset(),
    ShipmentStatus.CANCELLED: frozenset(),
}


def validate_shipment_transition(current: ShipmentStatus, target: ShipmentStatus) -> None:
    """Raise DomainValidationError when transitioning between incompatible states."""
    if current == target:
        return
    allowed = ALLOWED_SHIPMENT_TRANSITIONS.get(current, frozenset())
    if target not in allowed:
        raise DomainValidationError(
            f"Invalid shipment transition from '{current.value}' to '{target.value}'.",
            details={
                "current_status": current.value,
                "target_status": target.value,
                "allowed_targets": sorted(s.value for s in allowed),
            },
        )
