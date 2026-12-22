"""Tests validating SQLAlchemy model metadata, constraints, and defaults."""

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.enums import DataSource, RiskLevel, TempZone
from app.models import Organization, Product, Shipment, SpoilagePrediction, Warehouse

EXPECTED_TABLES = {
    "organizations",
    "users",
    "products",
    "vehicles",
    "shipments",
    "shipment_items",
    "gps_events",
    "sensor_readings",
    "spoilage_predictions",
    "warehouses",
    "warehouse_capacity",
    "inventory",
    "buyers",
    "purchase_orders",
    "rescue_cases",
    "rescue_recommendations",
    "approvals",
    "inspections",
    "notifications",
    "agent_runs",
    "agent_tool_calls",
    "audit_logs",
}


def test_all_expected_tables_registered() -> None:
    assert EXPECTED_TABLES.issubset(set(Base.metadata.tables.keys()))


def test_organization_slug_unique(db_session: Session) -> None:
    db_session.add(Organization(name="Org One", slug="same-slug"))
    db_session.commit()

    db_session.add(Organization(name="Org Two", slug="same-slug"))
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_spoilage_prediction_defaults_safety_guarantee_false(db_session: Session) -> None:
    org = Organization(name="Co-op", slug="coop-1")
    db_session.add(org)
    db_session.flush()

    shipment = Shipment(
        organization_id=org.id,
        shipment_code="SHP-TEST-1",
        origin_name="Origin",
        origin_lat=25.6,
        origin_lng=85.1,
        destination_name="Dest",
        destination_lat=25.5,
        destination_lng=85.2,
    )
    db_session.add(shipment)
    db_session.flush()

    pred = SpoilagePrediction(
        shipment_id=shipment.id,
        risk_score=72.5,
        risk_level=RiskLevel.HIGH,
        model_version="baseline-v0.1",
    )
    db_session.add(pred)
    db_session.commit()
    db_session.refresh(pred)

    assert pred.is_safety_guarantee is False
    assert pred.data_source == DataSource.SYNTHETIC_DEMO


def test_warehouse_and_product_creation(db_session: Session) -> None:
    org = Organization(name="Cold Hub Org", slug="cold-hub-org")
    db_session.add(org)
    db_session.flush()

    wh = Warehouse(
        organization_id=org.id,
        name="Test Cold Store",
        city="Patna",
        latitude=25.62,
        longitude=85.17,
        temp_zone=TempZone.COOL,
        cost_per_kg_day_inr=0.85,
    )
    prod = Product(
        name="Mango",
        category="fruit",
        temp_zone=TempZone.COOL,
        optimal_temp_min_c=10.0,
        optimal_temp_max_c=13.0,
        typical_shelf_life_hours=240,
    )
    db_session.add_all([wh, prod])
    db_session.commit()
    assert wh.id is not None
    assert prod.id is not None
