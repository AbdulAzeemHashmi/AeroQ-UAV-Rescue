"""Analytics and benchmarking summary endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from aeroq.database.connection import get_db
from aeroq.database.repositories import (
    AIPredictionRepository,
    DroneRepository,
    QuantumResultRepository,
    ScenarioRepository,
    SimulationRepository,
)
from aeroq.ml.predict import HealthPredictor
from aeroq.services.simulation_service import simulation_manager

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/overview")
def analytics_overview(db: Session = Depends(get_db)) -> dict:
    scenarios = ScenarioRepository(db).list_all()
    drones = DroneRepository(db).list_all()
    sims = SimulationRepository(db).list_all()
    q_results = QuantumResultRepository(db).list_all(limit=20)
    ai_preds = AIPredictionRepository(db).list_recent(limit=20)
    ml_metrics = HealthPredictor().get_metrics()

    total_targets = sum(len(s.rescue_targets) for s in scenarios)
    avg_battery = (
        round(sum(d.current_battery for d in drones) / len(drones), 1) if drones else 0.0
    )
    avg_health = (
        round(sum(d.health_score for d in drones) / len(drones), 3) if drones else 0.0
    )

    active_sims = [
        simulation_manager.serialize_state(sid) for sid in simulation_manager.list_active_ids()
    ]

    return {
        "counts": {
            "scenarios": len(scenarios),
            "drones": len(drones),
            "total_targets": total_targets,
            "simulations_logged": len(sims),
            "active_simulations": len(active_sims),
            "quantum_runs": len(q_results),
            "ai_alerts": sum(1 for p in ai_preds if p.prediction != "Normal"),
        },
        "fleet": {
            "average_battery_pct": avg_battery,
            "average_health_score": avg_health,
        },
        "latest_quantum": {
            "algorithm": q_results[0].algorithm_name,
            "qubit_count": q_results[0].qubit_count,
            "objective_score": q_results[0].objective_score,
            "feasibility_status": q_results[0].feasibility_status,
            "execution_time": q_results[0].execution_time,
        }
        if q_results
        else None,
        "ml_summary": {
            "classical_f1": ml_metrics["classical_gru"]["f1_macro"],
            "hybrid_f1": ml_metrics["hybrid_quantum_gru"]["f1_macro"],
        }
        if ml_metrics
        else None,
        "active_simulations": active_sims,
    }
