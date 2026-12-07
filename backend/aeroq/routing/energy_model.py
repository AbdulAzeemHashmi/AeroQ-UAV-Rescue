"""Distance, flight time, and battery consumption models for simulated UAVs."""

import math


EARTH_RADIUS_M = 6_371_000.0


def haversine_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance in meters between two WGS84 coordinates."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    )
    return 2.0 * EARTH_RADIUS_M * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def estimate_flight_energy_pct(
    distance_m: float,
    max_range_m: float = 8500.0,
    payload_kg: float = 2.0,
    wind_speed_mps: float = 5.0,
) -> float:
    """Estimate battery percentage consumed for a given flight distance.

    Uses a transparent linear + aerodynamic wind/payload scaling model:
    base_pct = (distance_m / max_range_m) * 100
    multiplied by payload and wind factors.
    """
    if max_range_m <= 0:
        return 100.0
    base_pct = (distance_m / max_range_m) * 100.0
    payload_factor = 1.0 + 0.04 * max(0.0, payload_kg)
    wind_factor = 1.0 + 0.015 * max(0.0, wind_speed_mps)
    return round(base_pct * payload_factor * wind_factor, 3)


def has_sufficient_battery(
    current_battery_pct: float,
    mission_distance_m: float,
    return_distance_m: float,
    max_range_m: float,
    reserve_pct: float = 15.0,
    payload_kg: float = 2.0,
    wind_speed_mps: float = 5.0,
) -> bool:
    """Verify drone can complete mission, return to base, and retain safety reserve."""
    needed = estimate_flight_energy_pct(
        mission_distance_m + return_distance_m,
        max_range_m=max_range_m,
        payload_kg=payload_kg,
        wind_speed_mps=wind_speed_mps,
    )
    return (current_battery_pct - needed) >= reserve_pct
