"""Tests ensuring synthetic demo seed script is idempotent and clearly tagged."""

from sqlalchemy.orm import Session

from app.db.enums import DataSource
from app.db.seed import seed_demo_data
from app.models import Buyer, PurchaseOrder, Shipment, Warehouse


def test_seed_demo_data_is_idempotent(db_session: Session) -> None:
    first = seed_demo_data(db_session)
    second = seed_demo_data(db_session)

    assert first == second
    assert first["organizations"] == 2
    assert first["products"] == 3
    assert first["shipments"] == 1
    assert first["warehouses"] == 3
    assert first["buyers"] == 4
    assert first["rescue_cases"] == 1


def test_seed_records_marked_synthetic_demo(db_session: Session) -> None:
    seed_demo_data(db_session)
    shipments = db_session.query(Shipment).all()
    warehouses = db_session.query(Warehouse).all()
    buyers = db_session.query(Buyer).all()
    orders = db_session.query(PurchaseOrder).all()

    assert all(s.data_source == DataSource.SYNTHETIC_DEMO for s in shipments)
    assert all(w.data_source == DataSource.SYNTHETIC_DEMO for w in warehouses)
    assert all(b.data_source == DataSource.SYNTHETIC_DEMO for b in buyers)
    assert sum(o.requested_qty_kg for o in orders) == 1000.0


def test_seeded_demo_admins_have_valid_argon2_hashes(db_session: Session) -> None:
    from app.db.seed import DEMO_ADMIN_PASSWORD
    from app.models import User
    from app.security.passwords import verify_password

    seed_demo_data(db_session)
    admins = db_session.query(User).all()
    assert len(admins) == 2
    assert all(u.hashed_password.startswith("$argon2id$") for u in admins)
    assert all(verify_password(DEMO_ADMIN_PASSWORD, u.hashed_password) for u in admins)
