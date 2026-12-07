"""Drone fleet and telemetry endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from aeroq.database.connection import get_db
from aeroq.database.repositories import DroneRepository

router = APIRouter(prefix="/api/drones", tags=["Drones"])


@router.get("")
def list_drones(scenario_id: str | None = None, db: Session = Depends(get_db)) -> list[dict]:
    drones = DroneRepository(db).list_all(scenario_id=scenario_id)
    return [
        {
            "id": d.id,
            "scenario_id": d.scenario_id,
            "drone_name": d.drone_name,
            "model_type": d.model_type,
            "battery_capacity": d.battery_capacity,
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
        for d in drones
    ]


@router.get("/{drone_id}")
def get_drone(drone_id: str, db: Session = Depends(get_db)) -> dict:
    d = DroneRepository(db).get_by_id(drone_id)
    if not d:
        raise HTTPException(status_code=404, detail="Drone not found.")
    return {
        "id": d.id,
        "scenario_id": d.scenario_id,
        "drone_name": d.drone_name,
        "model_type": d.model_type,
        "battery_capacity": d.battery_capacity,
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


@router.get("/{drone_id}/telemetry")
def get_drone_telemetry(drone_id: str, limit: int = 50, db: Session = Depends(get_db)) -> list[dict]:
    repo = DroneRepository(db)
    if not repo.get_by_id(drone_id):
        raise HTTPException(status_code=404, detail="Drone not found.")
    rows = repo.get_telemetry(drone_id, limit=limit)
    return [
        {
            "id": r.id,
            "timestamp": r.timestamp.isoformat(),
            "battery_percentage": r.battery_percentage,
            "motor_temperature": r.motor_temperature,
            "vibration": r.vibration,
            "gps_drift": r.gps_drift,
            "signal_strength": r.signal_strength,
            "sensor_data": r.sensor_data,
        }
        for r in rows
    ]
