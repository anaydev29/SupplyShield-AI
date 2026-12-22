"""Unit tests for the shipment lifecycle finite state machine."""

import pytest

from app.core.exceptions import DomainValidationError
from app.db.enums import ShipmentStatus
from app.services.shipment_fsm import validate_shipment_transition


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (ShipmentStatus.DRAFT, ShipmentStatus.DISPATCHED),
        (ShipmentStatus.DISPATCHED, ShipmentStatus.IN_TRANSIT),
        (ShipmentStatus.IN_TRANSIT, ShipmentStatus.AT_RISK),
        (ShipmentStatus.AT_RISK, ShipmentStatus.RESCUED),
        (ShipmentStatus.RESCUED, ShipmentStatus.DELIVERED),
        (ShipmentStatus.IN_TRANSIT, ShipmentStatus.IN_TRANSIT),
    ],
)
def test_valid_transitions_allowed(current: ShipmentStatus, target: ShipmentStatus) -> None:
    validate_shipment_transition(current, target)


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (ShipmentStatus.DRAFT, ShipmentStatus.DELIVERED),
        (ShipmentStatus.DRAFT, ShipmentStatus.RESCUED),
        (ShipmentStatus.DELIVERED, ShipmentStatus.IN_TRANSIT),
        (ShipmentStatus.CANCELLED, ShipmentStatus.DISPATCHED),
    ],
)
def test_invalid_transitions_rejected(current: ShipmentStatus, target: ShipmentStatus) -> None:
    with pytest.raises(DomainValidationError):
        validate_shipment_transition(current, target)
