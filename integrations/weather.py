"""Cached Open-Meteo weather adapter with deterministic offline fixture fallback.

IMPORTANT: Open-Meteo's public free tier is strictly NON-COMMERCIAL (CC-BY 4.0).
Commercial deployments must self-host Open-Meteo or use a paid customer endpoint.
"""

import json
import time
import urllib.request
from dataclasses import asdict, dataclass
from typing import Any

OPEN_METEO_ATTRIBUTION = "Weather data by Open-Meteo.com (CC-BY 4.0, non-commercial free tier)"


@dataclass(frozen=True)
class WeatherSnapshot:
    latitude: float
    longitude: float
    ambient_temp_c: float
    relative_humidity_pct: float
    precipitation_mm: float
    heat_risk_flag: bool
    source: str
    attribution: str


class WeatherAdapter:
    """Fetch hourly ambient weather with in-memory TTL caching and offline fallback."""

    def __init__(
        self,
        *,
        mode: str = "fixture",
        base_url: str = "https://api.open-meteo.com/v1/forecast",
        cache_ttl_seconds: int = 900,
    ) -> None:
        self.mode = mode
        self.base_url = base_url.rstrip("/")
        self.cache_ttl_seconds = cache_ttl_seconds
        self._cache: dict[tuple[float, float], tuple[float, WeatherSnapshot]] = {}

    def _fixture_snapshot(self, lat: float, lng: float) -> WeatherSnapshot:
        # Deterministic synthetic Bihar-corridor ambient reading.
        base_temp = 31.5 + ((round(lat, 2) * 10) % 4) * 0.6
        return WeatherSnapshot(
            latitude=round(lat, 4),
            longitude=round(lng, 4),
            ambient_temp_c=round(base_temp, 1),
            relative_humidity_pct=68.0,
            precipitation_mm=0.0,
            heat_risk_flag=base_temp >= 32.0,
            source="synthetic_fixture",
            attribution="Synthetic offline weather fixture (no external API call)",
        )

    def get_current(self, lat: float, lng: float) -> dict[str, Any]:
        key = (round(lat, 2), round(lng, 2))
        now = time.monotonic()
        cached = self._cache.get(key)
        if cached and (now - cached[0]) < self.cache_ttl_seconds:
            return asdict(cached[1])

        snapshot: WeatherSnapshot | None = None
        if self.mode == "live":
            url = (
                f"{self.base_url}?latitude={lat:.4f}&longitude={lng:.4f}"
                "&current=temperature_2m,relative_humidity_2m,precipitation"
            )
            try:
                with urllib.request.urlopen(url, timeout=6) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                current = payload["current"]
                temp_c = float(current["temperature_2m"])
                snapshot = WeatherSnapshot(
                    latitude=round(lat, 4),
                    longitude=round(lng, 4),
                    ambient_temp_c=temp_c,
                    relative_humidity_pct=float(current["relative_humidity_2m"]),
                    precipitation_mm=float(current.get("precipitation", 0.0)),
                    heat_risk_flag=temp_c >= 32.0,
                    source="open_meteo_live",
                    attribution=OPEN_METEO_ATTRIBUTION,
                )
            except Exception:
                snapshot = None

        if snapshot is None:
            snapshot = self._fixture_snapshot(lat, lng)

        self._cache[key] = (now, snapshot)
        return asdict(snapshot)
