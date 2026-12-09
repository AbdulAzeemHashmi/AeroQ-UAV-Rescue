"""Simulation registry and persistence bridge."""

from datetime import datetime, timezone
from typing import Any
import uuid
from sqlalchemy.orm import Session

from aeroq.core.exceptions import ResourceNotFoundError
from aeroq.database.models import AIPrediction, Mission, QuantumResult, Scenario, Simulation, SimulationEvent, Telemetry
from aeroq.database.repositories import ScenarioRepository
from aeroq.ml.predict import HealthPredictor
from aeroq.orchestration.mission_controller import MissionController
from aeroq.routing.astar import AStarRoutePlanner
from aeroq.simulation.drone import SimulatedDrone
from aeroq.simulation.engine import SimulationEngine, SimulationState, SimulatedTarget


class SimulationManager:
    """Manages active simulation engines in memory and persists milestones to DB."""

    def __init__(self) -> None:
        self._engines: dict[str, SimulationEngine] = {}
        self._hazard_cache: dict[str, list[dict]] = {}
        self.predictor = HealthPredictor()
        self.controller = MissionController(self.predictor)

    def create_simulation(
        self,
        db: Session,
        scenario_id: str,
        simulation_name: str | None = None,
        random_seed: int = 42,
    ) -> SimulationEngine:
        scenario = ScenarioRepository(db).get_by_id(scenario_id)
        if not scenario:
            raise ResourceNotFoundError(f"Scenario {scenario_id} not found.")

        sim_id = str(uuid.uuid4())
        sim_record = Simulation(
            id=sim_id,
            scenario_id=scenario.id,
            simulation_name=simulation_name or f"{scenario.name} Run",
            simulation_status="created",
            random_seed=random_seed,
            start_time=datetime.now(timezone.utc),
            configuration=scenario.configuration,
        )
        db.add(sim_record)
        db.commit()

        cfg = scenario.configuration or {}
        bounds = cfg.get("bounds", {"min_lat": 33.6780, "max_lat": 33.6940, "min_lon": 73.0615, "max_lon": 73.0815})
        obstacles = cfg.get("obstacles", [])
        no_fly = cfg.get("no_fly_zones", [])
        hazards = cfg.get("hazard_zones", [])
        base_station = cfg.get("base_station", {"lat": 33.6805, "lon": 73.0645})
        wind_speed = float(cfg.get("wind_speed_mps", 5.0))

        planner = AStarRoutePlanner(
            bounds=bounds,
            obstacles=obstacles,
            no_fly_zones=no_fly,
            hazard_zones=hazards,
        )

        drones_map = {}
        for d in scenario.drones:
            pos = d.current_position or base_station
            drones_map[d.id] = SimulatedDrone(
                id=d.id,
                drone_name=d.drone_name,
                lat=float(pos["lat"]),
                lon=float(pos["lon"]),
                battery_pct=float(d.current_battery),
                flight_speed_mps=float(d.flight_speed),
                max_range_m=float(d.max_range),
                payload_capacity_kg=float(d.payload_capacity),
                thermal_capable=bool(d.thermal_capable),
                health_score=float(d.health_score),
                status="Available",
            )

        targets_map = {}
        for t in scenario.rescue_targets:
            req = t.sensor_requirements or {}
            targets_map[t.id] = SimulatedTarget(
                id=t.id,
                name=t.name,
                lat=float(t.latitude),
                lon=float(t.longitude),
                priority=int(t.priority),
                thermal_required=bool(req.get("thermal", False)),
                status="pending",
            )

        state = SimulationState(
            simulation_id=sim_id,
            scenario_id=scenario.id,
            status="created",
            random_seed=random_seed,
            base_station=base_station,
            wind_speed_mps=wind_speed,
            drones=drones_map,
            targets=targets_map,
        )
        engine = SimulationEngine(state, planner)
        self._engines[sim_id] = engine
        self._hazard_cache[sim_id] = hazards
        return engine

    def get_engine(self, simulation_id: str) -> SimulationEngine:
        engine = self._engines.get(simulation_id)
        if not engine:
            raise ResourceNotFoundError(f"Active simulation {simulation_id} not found.")
        return engine

    def list_active_ids(self) -> list[str]:
        return list(self._engines.keys())

    def dispatch_and_persist(
        self,
        db: Session,
        simulation_id: str,
        method: str = "qaoa",
        qaoa_layers: int = 1,
        shots: int = 512,
    ) -> dict[str, Any]:
        engine = self.get_engine(simulation_id)
        hazards = self._hazard_cache.get(simulation_id, [])
        res = self.controller.dispatch_missions(
            engine,
            hazard_zones=hazards,
            method=method,
            qaoa_layers=qaoa_layers,
            shots=shots,
            seed=engine.state.random_seed,
        )
        if res.get("qubit_count", 0) > 0:
            db.add(
                QuantumResult(
                    simulation_id=simulation_id,
                    algorithm_name=method.upper(),
                    qubit_count=res["qubit_count"],
                    qaoa_layers=qaoa_layers,
                    shots=shots,
                    objective_score=float(res.get("objective_score", 0.0)),
                    best_bitstring=res.get("best_bitstring", ""),
                    assignments={"items": res.get("assignments", [])},
                    feasibility_status=res.get("feasibility_status", "FEASIBLE"),
                    execution_time=float(res.get("execution_time_s", 0.0)),
                    backend_name="qiskit_statevector_sampler" if method == "qaoa" else "classical",
                )
            )
        for a in res.get("assignments", []):
            db.add(
                Mission(
                    drone_id=a["drone_id"],
                    target_id=a["target_id"],
                    simulation_id=simulation_id,
                    assignment_method=method,
                    status="assigned",
                )
            )
        db.commit()
        return res

    def step_simulation(self, db: Session, simulation_id: str, dt_seconds: float = 2.0) -> dict[str, Any]:
        engine = self.get_engine(simulation_id)
        if engine.state.status != "running":
            engine.state.status = "running"

        step_info = engine.step(dt_seconds=dt_seconds)
        hazards = self._hazard_cache.get(simulation_id, [])
        replan_info = self.controller.check_health_and_replan(engine, hazard_zones=hazards)

        for pred in replan_info.get("predictions", []):
            if pred["prediction"] != "Normal":
                db.add(
                    AIPrediction(
                        drone_id=pred["drone_id"],
                        simulation_id=simulation_id,
                        model_name=pred["model_name"],
                        prediction=pred["prediction"],
                        confidence=pred["confidence"],
                        prediction_probabilities=pred["probabilities"],
                    )
                )
        if replan_info.get("replanned"):
            db.add(
                SimulationEvent(
                    simulation_id=simulation_id,
                    event_type="dynamic_replan",
                    description=f"AI detected fault on {replan_info['recalled_drones']} and replanned.",
                    event_data=replan_info,
                )
            )
        # Persist telemetry snapshot every 5 ticks to avoid unbounded DB growth
        if engine.state.tick % 5 == 0:
            for d in engine.state.drones.values():
                db.add(
                    Telemetry(
                        drone_id=d.id,
                        simulation_id=simulation_id,
                        battery_percentage=d.battery_pct,
                        motor_temperature=d.motor_temperature,
                        vibration=d.vibration,
                        gps_drift=d.gps_drift,
                        signal_strength=d.signal_strength,
                        sensor_data={"status": d.status, "fault_mode": d.fault_mode},
                    )
                )
        if engine.state.status == "completed":
            sim_row = db.get(Simulation, simulation_id)
            if sim_row:
                sim_row.simulation_status = "completed"
                sim_row.end_time = datetime.now(timezone.utc)
        db.commit()
        return {**step_info, "ai_replan": replan_info, "state": self.serialize_state(simulation_id)}

    def reset_simulation(self, db: Session, simulation_id: str) -> dict[str, Any]:
        """Reset an active simulation back to its initial scenario state."""
        old_engine = self.get_engine(simulation_id)
        scenario = ScenarioRepository(db).get_by_id(old_engine.state.scenario_id)
        if not scenario:
            raise ResourceNotFoundError(f"Scenario {old_engine.state.scenario_id} not found.")

        cfg = scenario.configuration or {}
        base_station = cfg.get("base_station", {"lat": 37.7535, "lon": -122.4280})
        drones_map = {
            d.id: SimulatedDrone(
                id=d.id,
                drone_name=d.drone_name,
                lat=float((d.current_position or base_station)["lat"]),
                lon=float((d.current_position or base_station)["lon"]),
                battery_pct=float(d.current_battery),
                flight_speed_mps=float(d.flight_speed),
                max_range_m=float(d.max_range),
                payload_capacity_kg=float(d.payload_capacity),
                thermal_capable=bool(d.thermal_capable),
                health_score=float(d.health_score),
                status="Available",
            )
            for d in scenario.drones
        }
        targets_map = {
            t.id: SimulatedTarget(
                id=t.id,
                name=t.name,
                lat=float(t.latitude),
                lon=float(t.longitude),
                priority=int(t.priority),
                thermal_required=bool((t.sensor_requirements or {}).get("thermal", False)),
                status="pending",
            )
            for t in scenario.rescue_targets
        }
        new_state = SimulationState(
            simulation_id=simulation_id,
            scenario_id=scenario.id,
            status="created",
            random_seed=old_engine.state.random_seed,
            base_station=base_station,
            wind_speed_mps=float(cfg.get("wind_speed_mps", 5.0)),
            drones=drones_map,
            targets=targets_map,
        )
        self._engines[simulation_id] = SimulationEngine(new_state, old_engine.planner)
        return self.serialize_state(simulation_id)

    def serialize_state(self, simulation_id: str) -> dict[str, Any]:
        engine = self.get_engine(simulation_id)
        s = engine.state
        return {
            "simulation_id": s.simulation_id,
            "scenario_id": s.scenario_id,
            "status": s.status,
            "tick": s.tick,
            "elapsed_seconds": round(s.elapsed_seconds, 1),
            "speed_multiplier": s.speed_multiplier,
            "replanning_count": s.replanning_count,
            "failure_count": s.failure_count,
            "drones": [
                {
                    "id": d.id,
                    "drone_name": d.drone_name,
                    "lat": round(d.lat, 6),
                    "lon": round(d.lon, 6),
                    "battery_pct": round(d.battery_pct, 2),
                    "health_score": round(d.health_score, 3),
                    "status": d.status,
                    "assigned_target_id": d.assigned_target_id,
                    "route": d.route,
                    "motor_temperature": d.motor_temperature,
                    "vibration": d.vibration,
                    "gps_drift": d.gps_drift,
                    "signal_strength": d.signal_strength,
                    "fault_mode": d.fault_mode,
                    "total_distance_m": round(d.total_distance_m, 1),
                }
                for d in s.drones.values()
            ],
            "targets": [
                {
                    "id": t.id,
                    "name": t.name,
                    "lat": t.lat,
                    "lon": t.lon,
                    "priority": t.priority,
                    "thermal_required": t.thermal_required,
                    "status": t.status,
                    "assigned_drone_id": t.assigned_drone_id,
                }
                for t in s.targets.values()
            ],
            "events": s.events[-30:],
        }


simulation_manager = SimulationManager()
