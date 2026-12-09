"""Classical A* route planning endpoint."""

from dataclasses import asdict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from aeroq.database.connection import get_db
from aeroq.database.repositories import ScenarioRepository
from aeroq.routing.astar import AStarRoutePlanner
from aeroq.schemas.simulations import RoutePlanRequest

router = APIRouter(prefix="/api/routing", tags=["Routing"])


@router.post("/plan")
def plan_route(payload: RoutePlanRequest, db: Session = Depends(get_db)) -> dict:
    scenario = ScenarioRepository(db).get_by_id(payload.scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found.")
    cfg = scenario.configuration or {}
    planner = AStarRoutePlanner(
        bounds=cfg.get("bounds", {"min_lat": 33.6780, "max_lat": 33.6940, "min_lon": 73.0615, "max_lon": 73.0815}),
        obstacles=cfg.get("obstacles", []),
        no_fly_zones=cfg.get("no_fly_zones", []),
        hazard_zones=cfg.get("hazard_zones", []),
    )
    res = planner.plan_route(
        start_lat=payload.start_lat,
        start_lon=payload.start_lon,
        end_lat=payload.end_lat,
        end_lon=payload.end_lon,
        flight_speed_mps=payload.flight_speed_mps,
        max_range_m=payload.max_range_m,
        wind_speed_mps=float(cfg.get("wind_speed_mps", 5.0)),
    )
    return asdict(res)
