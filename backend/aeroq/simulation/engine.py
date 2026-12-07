"""Core simulation engine managing UAV swarm state, target rescue progress, and events."""

from dataclasses import dataclass, field
import random
from typing import Any

from aeroq.routing.astar import AStarRoutePlanner
from aeroq.simulation.drone import SimulatedDrone


@dataclass
class SimulatedTarget:
    id: str
    name: str
    lat: float
    lon: float
    priority: int
    thermal_required: bool = False
    status: str = "pending"  # pending, assigned, rescued
    assigned_drone_id: str | None = None
    rescued_at_tick: int | None = None


@dataclass
class SimulationState:
    simulation_id: str
    scenario_id: str
    status: str = "created"  # created, running, paused, completed
    tick: int = 0
    elapsed_seconds: float = 0.0
    speed_multiplier: float = 1.0
    random_seed: int = 42
    base_station: dict[str, float] = field(default_factory=lambda: {"lat": 37.7535, "lon": -122.4280})
    wind_speed_mps: float = 5.0
    drones: dict[str, SimulatedDrone] = field(default_factory=dict)
    targets: dict[str, SimulatedTarget] = field(default_factory=dict)
    events: list[dict[str, Any]] = field(default_factory=list)
    replanning_count: int = 0
    failure_count: int = 0


class SimulationEngine:
    """In-memory deterministic simulation runner backed by A* routing."""

    def __init__(self, state: SimulationState, planner: AStarRoutePlanner) -> None:
        self.state = state
        self.planner = planner
        self.rng = random.Random(state.random_seed)

        # Warm up telemetry history (20 frames) so AI sequence model can run immediately
        for _ in range(20):
            for drone in self.state.drones.values():
                drone.record_telemetry(self.rng)

    def add_event(self, event_type: str, description: str, drone_id: str | None = None, data: dict | None = None) -> None:
        self.state.events.append(
            {
                "tick": self.state.tick,
                "elapsed_seconds": round(self.state.elapsed_seconds, 1),
                "event_type": event_type,
                "drone_id": drone_id,
                "description": description,
                "event_data": data or {},
            }
        )

    def assign_mission(self, drone_id: str, target_id: str) -> bool:
        drone = self.state.drones.get(drone_id)
        target = self.state.targets.get(target_id)
        if not drone or not target:
            return False

        route_res = self.planner.plan_route(
            drone.lat,
            drone.lon,
            target.lat,
            target.lon,
            flight_speed_mps=drone.flight_speed_mps,
            max_range_m=drone.max_range_m,
            payload_kg=drone.payload_capacity_kg,
            wind_speed_mps=self.state.wind_speed_mps,
        )
        if not route_res.feasible:
            self.add_event(
                "route_failed",
                f"A* found no feasible route for {drone.drone_name} -> {target.name}: {route_res.reason}",
                drone_id=drone_id,
            )
            return False

        drone.assigned_target_id = target_id
        drone.route = route_res.waypoints
        drone.route_index = 0
        drone.status = "In Flight"
        target.status = "assigned"
        target.assigned_drone_id = drone_id
        self.add_event(
            "mission_assigned",
            f"{drone.drone_name} dispatched to {target.name} ({route_res.distance_m:.0f}m via A*).",
            drone_id=drone_id,
            data={"target_id": target_id, "distance_m": route_res.distance_m},
        )
        return True

    def inject_fault(self, drone_id: str, fault_mode: str = "motor_degradation") -> bool:
        drone = self.state.drones.get(drone_id)
        if not drone:
            return False
        drone.fault_mode = fault_mode
        drone.health_score = 0.42 if fault_mode == "motor_degradation" else 0.15
        self.state.failure_count += 1
        # Immediately generate faulted telemetry frames so AI model sees the anomaly
        for _ in range(10):
            drone.record_telemetry(self.rng)
        self.add_event(
            "fault_injected",
            f"Simulated {fault_mode.replace('_', ' ')} detected on {drone.drone_name}.",
            drone_id=drone_id,
            data={"fault_mode": fault_mode},
        )
        return True

    def recall_drone_to_base(self, drone_id: str, new_status: str = "Degraded") -> str | None:
        """Mark drone degraded/critical, release its target, and route it back to base."""
        drone = self.state.drones.get(drone_id)
        if not drone:
            return None
        released_target_id = drone.assigned_target_id
        if released_target_id and released_target_id in self.state.targets:
            tgt = self.state.targets[released_target_id]
            if tgt.status != "rescued":
                tgt.status = "pending"
                tgt.assigned_drone_id = None

        drone.assigned_target_id = None
        drone.status = new_status
        rtb = self.planner.plan_route(
            drone.lat,
            drone.lon,
            self.state.base_station["lat"],
            self.state.base_station["lon"],
            flight_speed_mps=max(8.0, drone.flight_speed_mps * 0.7),
            max_range_m=drone.max_range_m,
        )
        if rtb.feasible:
            drone.route = rtb.waypoints
            drone.route_index = 0
        else:
            drone.route = []
        self.add_event(
            "drone_recalled",
            f"{drone.drone_name} marked {new_status} and recalled to base; target released for reassignment.",
            drone_id=drone_id,
            data={"released_target_id": released_target_id},
        )
        return released_target_id

    def step(self, dt_seconds: float = 2.0) -> dict[str, Any]:
        """Advance simulation by one tick."""
        dt = dt_seconds * self.state.speed_multiplier
        self.state.tick += 1
        self.state.elapsed_seconds += dt

        completed_targets: list[str] = []
        for drone in self.state.drones.values():
            drone.record_telemetry(self.rng)
            arrived = drone.step_movement(dt, wind_speed_mps=self.state.wind_speed_mps)
            if arrived and drone.status == "In Flight" and drone.assigned_target_id:
                tgt = self.state.targets.get(drone.assigned_target_id)
                if tgt and tgt.status != "rescued":
                    tgt.status = "rescued"
                    tgt.rescued_at_tick = self.state.tick
                    completed_targets.append(tgt.id)
                    self.add_event(
                        "target_rescued",
                        f"{drone.drone_name} reached and completed rescue at {tgt.name}.",
                        drone_id=drone.id,
                        data={"target_id": tgt.id},
                    )
                drone.assigned_target_id = None
                drone.route = []
                drone.status = "Available"

        if all(t.status == "rescued" for t in self.state.targets.values()) and self.state.targets:
            self.state.status = "completed"

        return {
            "tick": self.state.tick,
            "elapsed_seconds": round(self.state.elapsed_seconds, 1),
            "completed_targets": completed_targets,
            "simulation_status": self.state.status,
        }
