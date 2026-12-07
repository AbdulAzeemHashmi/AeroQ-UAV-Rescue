"""Quantum mission optimization and benchmarking endpoints."""

from dataclasses import asdict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from aeroq.database.connection import get_db
from aeroq.database.models import QuantumResult
from aeroq.database.repositories import QuantumResultRepository, ScenarioRepository
from aeroq.quantum.classical_baselines import (
    solve_exact_enumeration,
    solve_greedy,
    solve_simulated_annealing,
)
from aeroq.quantum.qaoa_solver import run_qaoa_optimization
from aeroq.quantum.qubo_builder import build_mission_qubo
from aeroq.schemas.simulations import QuantumOptimizeRequest

router = APIRouter(prefix="/api/quantum", tags=["Quantum"])


def _load_scenario_qubo(db: Session, scenario_id: str, max_qubits: int):
    scenario = ScenarioRepository(db).get_by_id(scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail=f"Scenario {scenario_id} not found.")
    cfg = scenario.configuration or {}
    base = cfg.get("base_station", {"lat": 37.7535, "lon": -122.4280})
    hazards = cfg.get("hazard_zones", [])
    wind = float(cfg.get("wind_speed_mps", 5.0))
    drones = [
        {
            "id": d.id,
            "drone_name": d.drone_name,
            "operational_status": d.operational_status,
            "current_position": d.current_position,
            "current_battery": d.current_battery,
            "flight_speed": d.flight_speed,
            "max_range": d.max_range,
            "payload_capacity": d.payload_capacity,
            "thermal_capable": d.thermal_capable,
            "health_score": d.health_score,
        }
        for d in scenario.drones
    ]
    targets = [
        {
            "id": t.id,
            "name": t.name,
            "latitude": t.latitude,
            "longitude": t.longitude,
            "priority": t.priority,
            "status": t.status,
            "sensor_requirements": t.sensor_requirements,
        }
        for t in scenario.rescue_targets
    ]
    return build_mission_qubo(
        drones=drones,
        targets=targets,
        base_station=base,
        hazard_zones=hazards,
        wind_speed_mps=wind,
        max_qubits=max_qubits,
    )


@router.post("/optimize")
def optimize_quantum(payload: QuantumOptimizeRequest, db: Session = Depends(get_db)) -> dict:
    problem = _load_scenario_qubo(db, payload.scenario_id, payload.max_qubits)
    q_res = run_qaoa_optimization(
        problem,
        reps=payload.reps,
        shots=payload.shots,
        optimizer_name=payload.optimizer_name,
        maxiter=payload.maxiter,
        seed=payload.seed,
        use_aer=payload.use_aer,
        noise_enabled=payload.noise_enabled,
    )

    record = QuantumResult(
        algorithm_name=q_res.algorithm_name,
        qubit_count=q_res.qubit_count,
        qaoa_layers=q_res.qaoa_layers,
        shots=q_res.shots,
        objective_score=q_res.objective_score,
        best_bitstring=q_res.best_bitstring,
        assignments={"items": q_res.assignments},
        feasibility_status=q_res.feasibility_status,
        execution_time=q_res.execution_time_s,
        backend_name=q_res.backend_name,
        configuration=payload.model_dump(),
    )
    saved = QuantumResultRepository(db).create(record)
    return {"id": saved.id, **asdict(q_res), "qubo_metadata": problem.metadata}


@router.post("/benchmark")
def benchmark_quantum_vs_classical(
    payload: QuantumOptimizeRequest, db: Session = Depends(get_db)
) -> dict:
    problem = _load_scenario_qubo(db, payload.scenario_id, payload.max_qubits)
    qaoa_res = run_qaoa_optimization(
        problem,
        reps=payload.reps,
        shots=payload.shots,
        optimizer_name=payload.optimizer_name,
        maxiter=payload.maxiter,
        seed=payload.seed,
        use_aer=payload.use_aer,
        noise_enabled=payload.noise_enabled,
    )
    greedy_res = solve_greedy(problem)
    exact_res = solve_exact_enumeration(problem)
    sa_res = solve_simulated_annealing(problem, seed=payload.seed)

    return {
        "scenario_id": payload.scenario_id,
        "qubo_metadata": problem.metadata,
        "qaoa": asdict(qaoa_res),
        "classical_baselines": [
            asdict(exact_res),
            asdict(greedy_res),
            asdict(sa_res),
        ],
    }


@router.get("/results")
def list_quantum_results(limit: int = 30, db: Session = Depends(get_db)) -> list[dict]:
    rows = QuantumResultRepository(db).list_all(limit=limit)
    return [
        {
            "id": r.id,
            "simulation_id": r.simulation_id,
            "algorithm_name": r.algorithm_name,
            "qubit_count": r.qubit_count,
            "qaoa_layers": r.qaoa_layers,
            "shots": r.shots,
            "objective_score": r.objective_score,
            "best_bitstring": r.best_bitstring,
            "assignments": r.assignments,
            "feasibility_status": r.feasibility_status,
            "execution_time": r.execution_time,
            "backend_name": r.backend_name,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]
