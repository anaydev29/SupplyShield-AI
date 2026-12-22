"""Routing comparison adapter supporting self-hosted OSRM and offline fixtures."""

import json
import urllib.request
from typing import Any

from integrations.geo import estimate_drive_minutes, estimate_road_distance_km


class RoutingAdapter:
    """Compare direct, bypass, and waypoint routes using local OSRM or deterministic fallback."""

    def __init__(
        self,
        *,
        mode: str = "fixture",
        base_url: str = "http://localhost:5000",
        fuel_cost_per_km_inr: float = 18.0,
    ) -> None:
        self.mode = mode
        self.base_url = base_url.rstrip("/")
        self.fuel_cost_per_km_inr = fuel_cost_per_km_inr

    def _query_osrm(
        self,
        origin_lat: float,
        origin_lng: float,
        dest_lat: float,
        dest_lng: float,
    ) -> tuple[float, int, list[list[float]]] | None:
        coords = f"{origin_lng},{origin_lat};{dest_lng},{dest_lat}"
        url = f"{self.base_url}/route/v1/driving/{coords}?overview=simplified&geometries=geojson"
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            route = data["routes"][0]
            km = round(float(route["distance"]) / 1000.0, 2)
            minutes = max(1, round(float(route["duration"]) / 60.0))
            polyline = route["geometry"]["coordinates"]
            return km, minutes, polyline
        except Exception:
            return None

    def compare_routes(
        self,
        *,
        origin_lat: float,
        origin_lng: float,
        dest_lat: float,
        dest_lng: float,
        congestion_delay_minutes: int = 0,
    ) -> list[dict[str, Any]]:
        """Return grounded or clearly labeled estimated route alternatives."""
        source = "osrm_local"
        osrm_result = (
            self._query_osrm(origin_lat, origin_lng, dest_lat, dest_lng)
            if self.mode == "local"
            else None
        )
        if osrm_result is not None:
            direct_km, direct_min, direct_poly = osrm_result
        else:
            source = "synthetic_estimate"
            direct_km = estimate_road_distance_km(origin_lat, origin_lng, dest_lat, dest_lng)
            direct_min = estimate_drive_minutes(direct_km, avg_speed_kmh=34.0)
            direct_poly = [[origin_lng, origin_lat], [dest_lng, dest_lat]]

        effective_direct_min = direct_min + max(0, congestion_delay_minutes)
        bypass_km = round(direct_km * 1.18, 2)
        bypass_min = estimate_drive_minutes(bypass_km, avg_speed_kmh=38.0)

        mid_lat = round((origin_lat + dest_lat) / 2.0 + 0.025, 6)
        mid_lng = round((origin_lng + dest_lng) / 2.0 + 0.035, 6)

        return [
            {
                "route_id": "route-direct",
                "label": "Original Corridor Route",
                "distance_km": direct_km,
                "estimated_minutes": effective_direct_min,
                "estimated_fuel_cost_inr": round(direct_km * self.fuel_cost_per_km_inr, 2),
                "time_saved_minutes": 0,
                "source": source,
                "coordinates": direct_poly,
            },
            {
                "route_id": "route-bypass",
                "label": "Alternative Arterial Bypass",
                "distance_km": bypass_km,
                "estimated_minutes": bypass_min,
                "estimated_fuel_cost_inr": round(bypass_km * self.fuel_cost_per_km_inr, 2),
                "time_saved_minutes": max(0, effective_direct_min - bypass_min),
                "source": (
                    "synthetic_estimate" if source == "synthetic_estimate" else "osrm_derived"
                ),
                "coordinates": [[origin_lng, origin_lat], [mid_lng, mid_lat], [dest_lng, dest_lat]],
            },
        ]
