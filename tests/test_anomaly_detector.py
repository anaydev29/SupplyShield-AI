"""Unit tests for deterministic cold-chain anomaly detection."""

from datetime import datetime, timedelta, timezone

from app.services.anomaly_detector import (
    ProductBand,
    compute_delay_minutes,
    evaluate_telemetry_anomalies,
)

TOMATO_BAND = ProductBand(
    name="Tomato",
    temp_min_c=10.0,
    temp_max_c=13.0,
    humidity_min_pct=85.0,
    humidity_max_pct=95.0,
)


def test_normal_telemetry_produces_no_alerts() -> None:
    alerts = evaluate_telemetry_anomalies(
        temperature_c=11.5,
        humidity_pct=90.0,
        reefer_fault=False,
        delay_minutes=15,
        product_bands=[TOMATO_BAND],
    )
    assert alerts == []


def test_temp_excursion_reefer_fault_and_delay_alerts() -> None:
    alerts = evaluate_telemetry_anomalies(
        temperature_c=18.5,
        humidity_pct=70.0,
        reefer_fault=True,
        delay_minutes=240,
        product_bands=[TOMATO_BAND],
    )
    codes = {a.code for a in alerts}
    assert "reefer_fault" in codes
    assert "temp_above_range" in codes
    assert "humidity_out_of_range" in codes
    assert "severe_eta_delay" in codes


def test_chilling_below_range_alert() -> None:
    alerts = evaluate_telemetry_anomalies(
        temperature_c=5.0,
        humidity_pct=90.0,
        reefer_fault=False,
        delay_minutes=0,
        product_bands=[TOMATO_BAND],
    )
    assert any(a.code == "temp_below_range" for a in alerts)


def test_compute_delay_minutes_handles_early_and_none() -> None:
    t0 = datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc)
    assert compute_delay_minutes(None, t0) == 0
    assert compute_delay_minutes(t0, t0 - timedelta(minutes=20)) == 0
    assert compute_delay_minutes(t0, t0 + timedelta(minutes=95)) == 95
