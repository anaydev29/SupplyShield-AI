"""Sample Indian agricultural corridor waypoints for synthetic simulations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Waypoint:
    name: str
    lat: float
    lng: float


# Illustrative Bihar -> Patna corridor (synthetic demo coordinates).
BIHAR_PATNA_CORRIDOR: tuple[Waypoint, ...] = (
    Waypoint("Vaishali Farm Hub", 25.6892, 85.1489),
    Waypoint("Hajipur Junction", 25.6858, 85.2146),
    Waypoint("Gandhi Setu Approach", 25.6355, 85.2055),
    Waypoint("Kankarbagh Bypass", 25.6001, 85.1620),
    Waypoint("Patna Wholesale Mandi", 25.5941, 85.1376),
)


def interpolate_corridor(
    waypoints: tuple[Waypoint, ...],
    progress: float,
) -> tuple[float, float]:
    """Return linearly interpolated (lat, lng) for progress in [0.0, 1.0]."""
    clamped = max(0.0, min(1.0, progress))
    if len(waypoints) == 1 or clamped == 0.0:
        return waypoints[0].lat, waypoints[0].lng
    if clamped == 1.0:
        return waypoints[-1].lat, waypoints[-1].lng

    segments = len(waypoints) - 1
    scaled = clamped * segments
    idx = min(int(scaled), segments - 1)
    local_t = scaled - idx
    a, b = waypoints[idx], waypoints[idx + 1]
    return (
        round(a.lat + (b.lat - a.lat) * local_t, 6),
        round(a.lng + (b.lng - a.lng) * local_t, 6),
    )
