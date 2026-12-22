"""Idempotent seed script populating synthetic Bihar -> Patna demo fixtures.

WARNING: Every record inserted by this script is tagged `data_source=synthetic_demo`
for local development, testing, and UI demonstrations only.
"""

from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.enums import (
    CommitmentStatus,
    DataSource,
    RescueCaseStatus,
    ShipmentStatus,
    TempZone,
    UserRole,
)
from app.db.session import SessionLocal
from app.models import (
    Buyer,
    Organization,
    Product,
    PurchaseOrder,
    RescueCase,
    SensorReading,
    Shipment,
    ShipmentItem,
    User,
    Vehicle,
    Warehouse,
    WarehouseCapacity,
)
from app.security.passwords import hash_password

DEMO_ADMIN_PASSWORD = "DemoPass123!"


def _get_or_create_org(db: Session, slug: str, name: str, region: str) -> Organization:
    existing = db.scalar(select(Organization).where(Organization.slug == slug))
    if existing:
        return existing
    org = Organization(name=name, slug=slug, region=region, is_active=True)
    db.add(org)
    db.flush()
    return org


def _get_or_create_product(db: Session, **kwargs) -> Product:
    existing = db.scalar(select(Product).where(Product.name == kwargs["name"]))
    if existing:
        return existing
    product = Product(**kwargs)
    db.add(product)
    db.flush()
    return product


def seed_demo_data(db: Session) -> dict[str, int]:
    """Populate repeatable synthetic demo records and return entity counts."""
    org_a = _get_or_create_org(db, "bihar-agri-coop-demo", "Bihar Agri Co-op (DEMO)", "Bihar")
    org_b = _get_or_create_org(db, "patna-logistics-demo", "Patna Fresh Logistics (DEMO)", "Bihar")

    # Local-only demo accounts using Argon2id hashing (never reuse in production).
    if not db.scalar(select(User).where(User.email == "ops-admin@supplyshield.example.com")):
        db.add(
            User(
                organization_id=org_a.id,
                email="ops-admin@supplyshield.example.com",
                full_name="Demo Ops Admin (Org A)",
                hashed_password=hash_password(DEMO_ADMIN_PASSWORD),
                role=UserRole.OPS_ADMIN,
            )
        )
    if not db.scalar(select(User).where(User.email == "patna-admin@supplyshield.example.com")):
        db.add(
            User(
                organization_id=org_b.id,
                email="patna-admin@supplyshield.example.com",
                full_name="Demo Ops Admin (Org B)",
                hashed_password=hash_password(DEMO_ADMIN_PASSWORD),
                role=UserRole.OPS_ADMIN,
            )
        )

    tomato = _get_or_create_product(
        db,
        name="Tomato",
        category="vegetable",
        temp_zone=TempZone.COOL,
        optimal_temp_min_c=10.0,
        optimal_temp_max_c=13.0,
        optimal_humidity_min_pct=85.0,
        optimal_humidity_max_pct=95.0,
        typical_shelf_life_hours=168,
    )
    potato = _get_or_create_product(
        db,
        name="Potato",
        category="vegetable",
        temp_zone=TempZone.COOL,
        optimal_temp_min_c=7.0,
        optimal_temp_max_c=10.0,
        optimal_humidity_min_pct=85.0,
        optimal_humidity_max_pct=95.0,
        typical_shelf_life_hours=720,
    )
    greens = _get_or_create_product(
        db,
        name="Leafy Greens",
        category="vegetable",
        temp_zone=TempZone.CHILLED,
        optimal_temp_min_c=0.0,
        optimal_temp_max_c=4.0,
        optimal_humidity_min_pct=90.0,
        optimal_humidity_max_pct=98.0,
        typical_shelf_life_hours=72,
    )

    vehicle = db.scalar(select(Vehicle).where(Vehicle.registration_no == "BR-01-DEMO-1042"))
    if not vehicle:
        vehicle = Vehicle(
            organization_id=org_a.id,
            registration_no="BR-01-DEMO-1042",
            vehicle_type="reefer_truck",
            capacity_kg=6000.0,
            has_refrigeration=True,
            data_source=DataSource.SYNTHETIC_DEMO,
        )
        db.add(vehicle)
        db.flush()

    now = datetime.now(timezone.utc)
    shipment = db.scalar(select(Shipment).where(Shipment.shipment_code == "SHP-1042"))
    if not shipment:
        shipment = Shipment(
            organization_id=org_a.id,
            shipment_code="SHP-1042",
            vehicle_id=vehicle.id,
            origin_name="Vaishali Farm Hub (DEMO)",
            origin_lat=25.6892,
            origin_lng=85.1489,
            destination_name="Patna Wholesale Mandi (DEMO)",
            destination_lat=25.5941,
            destination_lng=85.1376,
            status=ShipmentStatus.AT_RISK,
            dispatched_at=now - timedelta(hours=6),
            eta_original=now + timedelta(hours=2),
            eta_current=now + timedelta(hours=11, minutes=30),
            data_source=DataSource.SYNTHETIC_DEMO,
        )
        db.add(shipment)
        db.flush()
        db.add(
            ShipmentItem(
                shipment_id=shipment.id,
                product_id=tomato.id,
                quantity_kg=5000.0,
                initial_grade="A",
                harvested_at=now - timedelta(hours=18),
            )
        )
        db.add(
            SensorReading(
                shipment_id=shipment.id,
                temperature_c=18.5,
                humidity_pct=82.0,
                reefer_fault=True,
                recorded_at=now,
                data_source=DataSource.SYNTHETIC_DEMO,
            )
        )

    if not db.scalar(select(RescueCase).where(RescueCase.case_code == "RC-1042")):
        db.add(
            RescueCase(
                organization_id=org_a.id,
                case_code="RC-1042",
                shipment_id=shipment.id,
                trigger_reason="Simulated temperature excursion (18.5C) + 9.5h ETA delay",
                status=RescueCaseStatus.OPEN,
                data_source=DataSource.SYNTHETIC_DEMO,
            )
        )

    warehouses_spec = [
        (
            "Patna Cool Hub A (DEMO)",
            "Patna",
            25.6207,
            85.1719,
            TempZone.COOL,
            0.84,
            8000.0,
            6000.0,
        ),
        (
            "Hajipur Agri Store (DEMO)",
            "Hajipur",
            25.6858,
            85.2146,
            TempZone.COOL,
            0.72,
            10000.0,
            3500.0,
        ),
        (
            "Danapur Chilled Vault (DEMO)",
            "Danapur",
            25.6254,
            85.0445,
            TempZone.CHILLED,
            1.15,
            4000.0,
            2200.0,
        ),
    ]
    for name, city, lat, lng, zone, cost, total_kg, avail_kg in warehouses_spec:
        wh = db.scalar(select(Warehouse).where(Warehouse.name == name))
        if not wh:
            wh = Warehouse(
                organization_id=org_a.id,
                name=name,
                city=city,
                latitude=lat,
                longitude=lng,
                temp_zone=zone,
                cost_per_kg_day_inr=cost,
                data_source=DataSource.SYNTHETIC_DEMO,
            )
            db.add(wh)
            db.flush()
            db.add(
                WarehouseCapacity(
                    warehouse_id=wh.id,
                    total_capacity_kg=total_kg,
                    available_capacity_kg=avail_kg,
                    verified_at=now,
                    data_source=DataSource.SYNTHETIC_DEMO,
                )
            )

    # 4 demo buyers totaling 1,000 kg split demand (matching blueprint scenario)
    buyers_spec = [
        (
            "Retailer A (DEMO)",
            "retailer",
            "Patna",
            25.6093,
            85.1235,
            200.0,
            24.0,
            CommitmentStatus.CONFIRMED,
        ),
        (
            "Restaurant B (DEMO)",
            "restaurant",
            "Patna",
            25.6119,
            85.1440,
            150.0,
            26.0,
            CommitmentStatus.CONFIRMED,
        ),
        (
            "Wholesaler C (DEMO)",
            "wholesaler",
            "Fatuha",
            25.5123,
            85.3025,
            400.0,
            21.0,
            CommitmentStatus.PENDING,
        ),
        (
            "Processing Co D (DEMO)",
            "processor",
            "Bihta",
            25.5620,
            84.8726,
            250.0,
            19.5,
            CommitmentStatus.CONFIRMED,
        ),
    ]
    for name, btype, city, lat, lng, qty, price, status in buyers_spec:
        buyer = db.scalar(select(Buyer).where(Buyer.name == name))
        if not buyer:
            buyer = Buyer(
                organization_id=org_a.id,
                name=name,
                buyer_type=btype,
                city=city,
                latitude=lat,
                longitude=lng,
                data_source=DataSource.SYNTHETIC_DEMO,
            )
            db.add(buyer)
            db.flush()
            db.add(
                PurchaseOrder(
                    organization_id=org_a.id,
                    buyer_id=buyer.id,
                    product_id=(
                        greens.id
                        if btype == "restaurant"
                        else tomato.id
                        if btype != "processor"
                        else potato.id
                    ),
                    requested_qty_kg=qty,
                    offered_price_per_kg_inr=price,
                    commitment_status=status,
                    needed_by=now + timedelta(hours=18),
                    data_source=DataSource.SYNTHETIC_DEMO,
                )
            )

    db.commit()
    return {
        "organizations": db.query(Organization).count(),
        "products": db.query(Product).count(),
        "shipments": db.query(Shipment).count(),
        "warehouses": db.query(Warehouse).count(),
        "buyers": db.query(Buyer).count(),
        "rescue_cases": db.query(RescueCase).count(),
    }


def main() -> None:
    with SessionLocal() as db:
        counts = seed_demo_data(db)
        print("Seeded synthetic_demo data:", counts)


if __name__ == "__main__":
    main()
