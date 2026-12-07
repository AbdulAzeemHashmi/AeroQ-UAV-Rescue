"""Dynamic Mission Controller connecting AI health prediction, QAOA optimization, and A* routing."""

from typing import Any

from aeroq.ml.predict import HealthPredictor
from aeroq.quantum.classical_baselines import solve_greedy
from aeroq.quantum.qaoa_solver import run_qaoa_optimization
from aeroq.quantum.qubo_builder import build_mission_qubo
from aeroq.simulation.engine import SimulationEngine


class MissionController:
    """Coordinates initial dispatch and fault-triggered dynamic mission replanning."""

    def __init__(self, predictor: HealthPredictor) -> None:
        self.predictor = predictor

    def _build_qubo_inputs(self, engine: SimulationEngine) -> tuple[list[dict], list[dict]]:
        drones = [
            {
                "id": d.id,
                "drone_name": d.drone_name,
                "operational_status": d.status,
                "current_position": {"lat": d.lat, "lon": d.lon},
                "current_battery": d.battery_pct,
                "flight_speed": d.flight_speed_mps,
                "max_range": d.max_range_m,
                "payload_capacity": d.payload_capacity_kg,
                "thermal_capable": d.thermal_capable,
                "health_score": d.health_score,
            }
            for d in engine.state.drones.values()
        ]
        targets = [
            {
                "id": t.id,
                "name": t.name,
                "latitude": t.lat,
                "longitude": t.lon,
                "priority": t.priority,
                "status": t.status,
                "sensor_requirements": {"thermal": t.thermal_required},
            }
            for t in engine.state.targets.values()
        ]
        return drones, targets

    def dispatch_missions(
        self,
        engine: SimulationEngine,
        hazard_zones: list[dict] | None = None,
        method: str = "qaoa",
        qaoa_layers: int = 1,
        shots: int = 512,
        seed: int = 42,
    ) -> dict[str, Any]:
        """Optimize assignments and dispatch drones along A* routes."""
        drones, targets = self._build_qubo_inputs(engine)
        problem = build_mission_qubo(
            drones=drones,
            targets=targets,
            base_station=engine.state.base_station,
            hazard_zones=hazard_zones or [],
            wind_speed_mps=engine.state.wind_speed_mps,
            max_qubits=10,
        )

        if problem.num_qubits == 0:
            return {"method": method, "assignments": [], "feasibility_status": "EMPTY"}

        if method == "greedy":
            res = solve_greedy(problem)
            assignments = res.assignments
            feasibility = "FEASIBLE" if res.feasible else "INFEASIBLE"
            objective = res.objective_score
            exec_time = res.execution_time_s
            bitstring = res.bitstring
        else:
            q_res = run_qaoa_optimization(
                problem,
                reps=qaoa_layers,
                shots=shots,
                maxiter=45,
                seed=seed,
            )
            assignments = q_res.assignments
            feasibility = q_res.feasibility_status
            objective = q_res.objective_score
            exec_time = q_res.execution_time_s
            bitstring = q_res.best_bitstring

            # Honest fallback only if QAOA produced no feasible sample
            if not assignments and problem.pairs:
                greedy = solve_greedy(problem)
                assignments = greedy.assignments
                feasibility = "FALLBACK_GREEDY"

        dispatched = []
        for a in assignments:
            ok = engine.assign_mission(a["drone_id"], a["target_id"])
            if ok:
                dispatched.append(a)

        return {
            "method": method,
            "qubit_count": problem.num_qubits,
            "qaoa_layers": qaoa_layers,
            "shots": shots,
            "best_bitstring": bitstring,
            "feasibility_status": feasibility,
            "objective_score": objective,
            "execution_time_s": exec_time,
            "assignments": dispatched,
        }

    def check_health_and_replan(
        self,
        engine: SimulationEngine,
        hazard_zones: list[dict] | None = None,
        model_type: str = "hybrid_quantum_gru",
    ) -> dict[str, Any]:
        """Run AI health prediction on active drones; recall degraded/critical drones and replan."""
        predictions: list[dict[str, Any]] = []
        recalled_drones: list[str] = []

        if not self.predictor.is_ready():
            return {"predictions": [], "recalled_drones": [], "replanned": False}

        for drone in engine.state.drones.values():
            if drone.status in ("Offline", "Degraded", "Critical", "Returning"):
                continue
            if not drone.telemetry_history:
                continue

            pred = self.predictor.predict_sequence(drone.telemetry_history, model_type=model_type)
            pred["drone_id"] = drone.id
            pred["drone_name"] = drone.drone_name
            predictions.append(pred)

            if pred["prediction"] in ("Degraded", "Critical"):
                drone.health_score = round(
                    1.0 - pred["probabilities"].get("Critical", 0.0) - 0.5 * pred["probabilities"].get("Degraded", 0.0),
                    3,
                )
                engine.recall_drone_to_base(drone.id, new_status=pred["prediction"])
                recalled_drones.append(drone.id)

        replan_result = None
        if recalled_drones:
            engine.state.replanning_count += 1
            # Re-optimize for any pending targets
            pending_exist = any(t.status == "pending" for t in engine.state.targets.values())
            avail_exist = any(
                d.status in ("Available", "Assigned") for d in engine.state.drones.values()
            )
            if pending_exist and avail_exist:
                replan_result = self.dispatch_missions(
                    engine,
                    hazard_zones=hazard_zones,
                    method="qaoa",
                    qaoa_layers=1,
                    shots=512,
                    seed=engine.state.random_seed + engine.state.replanning_count,
                )
                engine.add_event(
                    "dynamic_replan",
                    f"Dynamic replanning triggered after AI detected {len(recalled_drones)} degraded/critical UAV(s).",
                    data={"recalled_drones": recalled_drones, "new_assignments": len(replan_result.get("assignments", []))},
                )

        return {
            "predictions": predictions,
            "recalled_drones": recalled_drones,
            "replanned": bool(recalled_drones),
            "replan_result": replan_result,
        }
