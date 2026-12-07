"""Polygon geometry helpers for obstacles, no-fly zones, and hazard regions."""

from typing import Sequence


def is_point_in_polygon(lat: float, lon: float, polygon: Sequence[Sequence[float]]) -> bool:
    """Ray-casting point-in-polygon test for [lat, lon] vertices."""
    n = len(polygon)
    if n < 3:
        return False
    inside = False
    j = n - 1
    for i in range(n):
        yi, xi = polygon[i][0], polygon[i][1]
        yj, xj = polygon[j][0], polygon[j][1]
        intersects = ((yi > lat) != (yj > lat)) and (
            lon < (xj - xi) * (lat - yi) / ((yj - yi) if (yj - yi) != 0 else 1e-12) + xi
        )
        if intersects:
            inside = not inside
        j = i
    return inside


def is_blocked_point(
    lat: float,
    lon: float,
    obstacles: list[dict],
    no_fly_zones: list[dict],
) -> bool:
    """Return True if coordinate lies inside any obstacle or no-fly zone."""
    for zone in obstacles + no_fly_zones:
        poly = zone.get("polygon", [])
        if poly and is_point_in_polygon(lat, lon, poly):
            return True
    return False


def point_hazard_multiplier(lat: float, lon: float, hazard_zones: list[dict]) -> float:
    """Return traversal cost multiplier (>= 1.0) for hazard regions."""
    multiplier = 1.0
    for hz in hazard_zones:
        poly = hz.get("polygon", [])
        if poly and is_point_in_polygon(lat, lon, poly):
            multiplier = max(multiplier, float(hz.get("risk_multiplier", 2.5)))
    return multiplier
