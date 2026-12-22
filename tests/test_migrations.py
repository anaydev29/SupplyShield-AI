"""Tests verifying Alembic upgrade, downgrade, and clean re-upgrade."""

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from tests.test_models import EXPECTED_TABLES


def test_alembic_upgrade_downgrade_cycle(temp_db_url: str) -> None:
    alembic_cfg = Config("backend/alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", temp_db_url)

    command.upgrade(alembic_cfg, "head")
    engine = create_engine(temp_db_url)
    tables_after_up = set(inspect(engine).get_table_names())
    assert EXPECTED_TABLES.issubset(tables_after_up)

    command.downgrade(alembic_cfg, "base")
    tables_after_down = set(inspect(engine).get_table_names())
    assert EXPECTED_TABLES.isdisjoint(tables_after_down)

    command.upgrade(alembic_cfg, "head")
    tables_after_reup = set(inspect(engine).get_table_names())
    assert EXPECTED_TABLES.issubset(tables_after_reup)
    engine.dispose()
