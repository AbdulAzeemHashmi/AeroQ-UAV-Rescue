"""Scenario CRUD endpoints."""

import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from aeroq.database.connection import get_db
from aeroq.database.models import Drone, RescueTarget, Scenario
from aeroq.database.repositories import ScenarioRepository
from aeroq.schemas.scenarios import ScenarioCreate

router = APIRouter(prefix="/api/scenarios", tags=["Scenarios"])


def _serialize_scenario(s: Scenario) -> dict:
    return {
        "id": s.id,
        "name": s.name,
        "disaster_type": s.disaster_type,
        "description": s.description,
        "location_name": s.location_name,
        "configuration": s.configuration,
        "status": s.status,
        "created_at": s.created_at.isoformat() if s.created_at else None,
        "drones": [
            {
                "id": d.id,
                "drone_name": d.drone_name,
                "model_type": d.model_type,
                "current_battery": d.current_battery,
                "flight_speed": d.flight_speed,
                "max_range": d.max_range,
                "payload_capacity": d.payload_capacity,
                "camera_type": d.camera_type,
                "thermal_capable": d.thermal_capable,
                "health_score": d.health_score,
                "operational_status": d.operational_status,
                "current_position": d.current_position,
            }
            for d in s.drones
        ],
        "rescue_targets": [
            {
                "id": t.id,
                "name": t.name,
                "latitude": t.latitude,
                "longitude": t.longitude,
                "priority": t.priority,
                "status": t.status,
                "sensor_requirements": t.sensor_requirements,
            }
            for t in s.rescue_targets
        ],
    }


@router.get("")
def list_scenarios(db: Session = Depends(get_db)) -> list[dict]:
    scenarios = ScenarioRepository(db).list_all()
    return [_serialize_scenario(s) for s in scenarios]


@router.get("/{scenario_id}")
def get_scenario(scenario_id: str, db: Session = Depends(get_db)) -> dict:
    s = ScenarioRepository(db).get_by_id(scenario_id)
    if not s:
        raise HTTPException(status_code=404, detail="Scenario not found.")
    return _serialize_scenario(s)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_scenario(payload: ScenarioCreate, db: Session = Depends(get_db)) -> dict:
    scenario = Scenario(
        id=f"scn-{uuid.uuid4().hex[:8]}",
        name=payload.name,
        disaster_type=payload.disaster_type,
        description=payload.description,
        location_name=payload.location_name,
        configuration=payload.configuration,
        status="active",
    )
    for d in payload.drones:
        scenario.drones.append(Drone(id=f"drn-{uuid.uuid4().hex[:8]}", **d.model_dump()))
    for t in payload.rescue_targets:
        scenario.rescue_targets.append(RescueTarget(id=f"tgt-{uuid.uuid4().hex[:8]}", **t.model_dump()))
    created = ScenarioRepository(db).create(scenario)
    return _serialize_scenario(created)


@router.delete("/{scenario_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scenario(scenario_id: str, db: Session = Depends(get_db)) -> None:
    repo = ScenarioRepository(db)
    s = repo.get_by_id(scenario_id)
    if not s:
        raise HTTPException(status_code=404, detail="Scenario not found.")
    repo.delete(s)
