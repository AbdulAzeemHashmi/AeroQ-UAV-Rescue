"""Tests for A* route planning, obstacle avoidance, and energy modeling."""

from aeroq.routing.astar import AStarRoutePlanner
from aeroq.routing.energy_model import estimate_flight_energy_pct, haversine_meters


def test_haversine_and_energy():
    d = haversine_meters(37.7535, -122.4280, 37.7628, -122.4215)
    assert 1000 < d < 1400
    e = estimate_flight_energy_pct(d, max_range_m=9000.0, payload_kg=2.5, wind_speed_mps=5.0)
    assert 10.0 < e < 25.0


def test_astar_direct_and_obstacle_avoidance():
    bounds = {"min_lat": 37.7520, "max_lat": 37.7680, "min_lon": -122.4300, "max_lon": -122.4100}
    obstacles = [
        {
            "id": "obs-1",
            "polygon": [
                [37.7570, -122.4240],
                [37.7595, -122.4240],
                [37.7595, -122.4200],
                [37.7570, -122.4200],
            ],
        }
    ]
    planner = AStarRoutePlanner(bounds=bounds, obstacles=obstacles, grid_size=30)
    res = planner.plan_route(37.7535, -122.4280, 37.7628, -122.4160)
    assert res.feasible is True
    assert len(res.waypoints) >= 2
    assert res.distance_m > 0


def test_astar_blocked_destination():
    bounds = {"min_lat": 37.7520, "max_lat": 37.7680, "min_lon": -122.4300, "max_lon": -122.4100}
    nfz = [
        {
            "id": "nfz-1",
            "polygon": [
                [37.7600, -122.4220],
                [37.7630, -122.4220],
                [37.7630, -122.4180],
                [37.7600, -122.4180],
            ],
        }
    ]
    planner = AStarRoutePlanner(bounds=bounds, no_fly_zones=nfz, grid_size=25)
    res = planner.plan_route(37.7535, -122.4280, 37.7615, -122.4200)
    assert res.feasible is False
    assert "no-fly" in res.reason.lower() or "obstacle" in res.reason.lower()
