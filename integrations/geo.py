"""Pure geospatial math utilities (portable across SQLite and PostgreSQL/PostGIS)."""

import math

EARTH_RADIUS_KM = 6371.0088
DEFAULT_ROAD_DETOUR_FACTOR = 1.28


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Compute great-circle distance in kilometers between two WGS84 points."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lng2 - lng1)

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    return round(EARTH_RADIUS_KM * c, 3)


def estimate_road_distance_km(
    lat1: float,
    lng1: float,
    lat2: float,
    lng2: float,
    *,
    detour_factor: float = DEFAULT_ROAD_DETOUR_FACTOR,
) -> float:
    """Estimate road distance from Haversine distance when OSRM is unavailable."""
    return round(haversine_km(lat1, lng1, lat2, lng2) * detour_factor, 2)


def estimate_drive_minutes(distance_km: float, *, avg_speed_kmh: float = 34.0) -> int:
    """Estimate driving duration in minutes from distance and average speed."""
    if distance_km <= 0.0:
        return 0
    return max(1, round((distance_km / max(5.0, avg_speed_kmh)) * 60.0))
