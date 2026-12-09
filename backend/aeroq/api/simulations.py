"""Simulation lifecycle, step, fault-injection, and state endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from aeroq.core.exceptions import ResourceNotFoundError
from aeroq.database.connection import get_db
from aeroq.database.repositories import SimulationRepository
from aeroq.schemas.simulations import FaultInjectRequest, SimulationCreateRequest, SpeedUpdateRequest
from aeroq.services.simulation_service import simulation_manager

router = APIRouter(prefix="/api/simulations", tags=["Simulations"])


@router.get("")
def list_simulations(db: Session = Depends(get_db)) -> list[dict]:
    sims = SimulationRepository(db).list_all()
    active_ids = set(simulation_manager.list_active_ids())
    return [
        {
            "id": s.id,
            "scenario_id": s.scenario_id,
            "simulation_name": s.simulation_name,
            "simulation_status": s.simulation_status,
            "random_seed": s.random_seed,
            "start_time": s.start_time.isoformat() if s.start_time else None,
            "is_active_in_memory": s.id in active_ids,
        }
        for s in sims
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_simulation(payload: SimulationCreateRequest, db: Session = Depends(get_db)) -> dict:
    try:
        engine = simulation_manager.create_simulation(
            db,
            scenario_id=payload.scenario_id,
            simulation_name=payload.simulation_name,
            random_seed=payload.random_seed,
        )
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    dispatch_res = None
    if payload.auto_dispatch:
        dispatch_res = simulation_manager.dispatch_and_persist(
            db, engine.state.simulation_id, method=payload.assignment_method
        )
        engine.state.status = "running"

    return {
        "simulation_id": engine.state.simulation_id,
        "dispatch": dispatch_res,
        "state": simulation_manager.serialize_state(engine.state.simulation_id),
    }


@router.get("/{simulation_id}/state")
def get_simulation_state(simulation_id: str) -> dict:
    try:
        return simulation_manager.serialize_state(simulation_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{simulation_id}/start")
def start_simulation(simulation_id: str) -> dict:
    try:
        engine = simulation_manager.get_engine(simulation_id)
        engine.state.status = "running"
        return simulation_manager.serialize_state(simulation_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{simulation_id}/pause")
def pause_simulation(simulation_id: str) -> dict:
    try:
        engine = simulation_manager.get_engine(simulation_id)
        engine.state.status = "paused"
        return simulation_manager.serialize_state(simulation_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{simulation_id}/resume")
def resume_simulation(simulation_id: str) -> dict:
    try:
        engine = simulation_manager.get_engine(simulation_id)
        engine.state.status = "running"
        return simulation_manager.serialize_state(simulation_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{simulation_id}/step")
def step_simulation(simulation_id: str, dt_seconds: float = 2.0, db: Session = Depends(get_db)) -> dict:
    try:
        return simulation_manager.step_simulation(db, simulation_id, dt_seconds=dt_seconds)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{simulation_id}/inject-fault")
def inject_fault(simulation_id: str, payload: FaultInjectRequest) -> dict:
    try:
        engine = simulation_manager.get_engine(simulation_id)
        ok = engine.inject_fault(payload.drone_id, payload.fault_mode)
        if not ok:
            raise HTTPException(status_code=404, detail="Drone not found in simulation.")
        return simulation_manager.serialize_state(simulation_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{simulation_id}/speed")
def update_speed(simulation_id: str, payload: SpeedUpdateRequest) -> dict:
    try:
        engine = simulation_manager.get_engine(simulation_id)
        engine.state.speed_multiplier = payload.speed_multiplier
        return simulation_manager.serialize_state(simulation_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{simulation_id}/reset")
def reset_simulation(simulation_id: str, db: Session = Depends(get_db)) -> dict:
    try:
        return simulation_manager.reset_simulation(db, simulation_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
