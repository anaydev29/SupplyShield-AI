"""Unit tests for geospatial math, weather caching, and routing fallback adapters."""

from integrations.geo import estimate_drive_minutes, estimate_road_distance_km, haversine_km
from integrations.routing import RoutingAdapter
from integrations.weather import WeatherAdapter


def test_haversine_bihar_to_patna_reasonable() -> None:
    # Vaishali (25.6892, 85.1489) -> Patna (25.5941, 85.1376) is ~10.6 km straight-line.
    dist = haversine_km(25.6892, 85.1489, 25.5941, 85.1376)
    assert 10.0 <= dist <= 11.5
    road = estimate_road_distance_km(25.6892, 85.1489, 25.5941, 85.1376)
    assert road > dist
    assert estimate_drive_minutes(road) >= 15


def test_weather_adapter_fixture_and_cache() -> None:
    adapter = WeatherAdapter(mode="fixture", cache_ttl_seconds=60)
    first = adapter.get_current(25.6, 85.15)
    second = adapter.get_current(25.6, 85.15)
    assert first == second
    assert first["source"] == "synthetic_fixture"
    assert "fixture" in first["attribution"].lower()


def test_routing_adapter_fixture_and_delay_comparison() -> None:
    adapter = RoutingAdapter(mode="fixture")
    options = adapter.compare_routes(
        origin_lat=25.6892,
        origin_lng=85.1489,
        dest_lat=25.5941,
        dest_lng=85.1376,
        congestion_delay_minutes=180,
    )
    assert len(options) == 2
    direct, bypass = options[0], options[1]
    assert direct["estimated_minutes"] > bypass["estimated_minutes"]
    assert bypass["time_saved_minutes"] > 120
    assert bypass["source"] == "synthetic_estimate"


def test_routing_adapter_local_osrm_falls_back_cleanly() -> None:
    adapter = RoutingAdapter(mode="local", base_url="http://127.0.0.1:59999")
    options = adapter.compare_routes(
        origin_lat=25.68,
        origin_lng=85.15,
        dest_lat=25.59,
        dest_lng=85.14,
    )
    assert len(options) == 2
    assert options[0]["source"] == "synthetic_estimate"
