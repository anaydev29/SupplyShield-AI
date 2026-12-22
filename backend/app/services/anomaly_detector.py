"""Deterministic cold-chain anomaly detection against product operating bands."""

from dataclasses import dataclass
from datetime import datetime, timezone

from app.schemas.shipments import TelemetryAlert

DELAY_WARNING_MINUTES = 60
DELAY_CRITICAL_MINUTES = 180


@dataclass(frozen=True)
class ProductBand:
    name: str
    temp_min_c: float
    temp_max_c: float
    humidity_min_pct: float
    humidity_max_pct: float


def compute_delay_minutes(
    eta_original: datetime | None,
    eta_current: datetime | None,
) -> int:
    """Return positive ETA slip in minutes, or 0 when on time/unknown."""
    if eta_original is None or eta_current is None:
        return 0
    orig = eta_original if eta_original.tzinfo else eta_original.replace(tzinfo=timezone.utc)
    curr = eta_current if eta_current.tzinfo else eta_current.replace(tzinfo=timezone.utc)
    delta_min = int((curr - orig).total_seconds() // 60)
    return max(0, delta_min)


def evaluate_telemetry_anomalies(
    *,
    temperature_c: float,
    humidity_pct: float | None,
    reefer_fault: bool,
    delay_minutes: int,
    product_bands: list[ProductBand],
) -> list[TelemetryAlert]:
    """Check incoming sensor & ETA telemetry against product cold-chain limits."""
    alerts: list[TelemetryAlert] = []

    if reefer_fault:
        alerts.append(
            TelemetryAlert(
                code="reefer_fault",
                severity="high",
                message="Refrigeration unit fault flag reported by telemetry.",
            )
        )

    for band in product_bands:
        if temperature_c > band.temp_max_c:
            over = round(temperature_c - band.temp_max_c, 1)
            alerts.append(
                TelemetryAlert(
                    code="temp_above_range",
                    severity="high" if over >= 3.0 else "medium",
                    message=(
                        f"{band.name} temp {temperature_c:.1f}C exceeds max "
                        f"{band.temp_max_c:.1f}C by {over:.1f}C."
                    ),
                )
            )
        elif temperature_c < band.temp_min_c:
            under = round(band.temp_min_c - temperature_c, 1)
            alerts.append(
                TelemetryAlert(
                    code="temp_below_range",
                    severity="medium",
                    message=(
                        f"{band.name} temp {temperature_c:.1f}C is below min "
                        f"{band.temp_min_c:.1f}C by {under:.1f}C."
                    ),
                )
            )

        if humidity_pct is not None and (
            humidity_pct < band.humidity_min_pct or humidity_pct > band.humidity_max_pct
        ):
            alerts.append(
                TelemetryAlert(
                    code="humidity_out_of_range",
                    severity="low",
                    message=(
                        f"{band.name} humidity {humidity_pct:.1f}% outside "
                        f"[{band.humidity_min_pct:.0f}%, {band.humidity_max_pct:.0f}%]."
                    ),
                )
            )

    if delay_minutes >= DELAY_CRITICAL_MINUTES:
        alerts.append(
            TelemetryAlert(
                code="severe_eta_delay",
                severity="high",
                message=f"ETA delayed by {delay_minutes} minutes ({delay_minutes / 60:.1f}h).",
            )
        )
    elif delay_minutes >= DELAY_WARNING_MINUTES:
        alerts.append(
            TelemetryAlert(
                code="moderate_eta_delay",
                severity="medium",
                message=f"ETA delayed by {delay_minutes} minutes.",
            )
        )

    return alerts
