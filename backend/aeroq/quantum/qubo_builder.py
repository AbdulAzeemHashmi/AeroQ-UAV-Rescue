"""QUBO formulation for UAV-to-target mission assignment."""

from dataclasses import dataclass, field
from typing import Any
from qiskit_optimization import QuadraticProgram
from qiskit_optimization.converters import QuadraticProgramToQubo

from aeroq.routing.collision_checker import point_hazard_multiplier
from aeroq.routing.energy_model import estimate_flight_energy_pct, has_sufficient_battery, haversine_meters


@dataclass
class CandidatePair:
    index: int
    var_name: str
    drone_id: str
    drone_name: str
    target_id: str
    target_name: str
    distance_m: float
    travel_time_s: float
    energy_pct: float
    risk_score: float
    priority: int
    health_score: float
    cost: float


@dataclass
class MissionQuboProblem:
    pairs: list[CandidatePair]
    drone_ids: list[str]
    target_ids: list[str]
    penalty: float
    quadratic_program: QuadraticProgram
    qubo: QuadraticProgram
    ising_operator: Any
    ising_offset: float
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def num_qubits(self) -> int:
        return self.qubo.get_num_binary_vars()


def build_mission_qubo(
    drones: list[dict[str, Any]],
    targets: list[dict[str, Any]],
    base_station: dict[str, float],
    hazard_zones: list[dict] | None = None,
    wind_speed_mps: float = 5.0,
    max_qubits: int = 10,
    weights: dict[str, float] | None = None,
) -> MissionQuboProblem:
    """Formulate the drone-target assignment problem as a QUBO and Ising Hamiltonian.

    Decision variable x(d, t) in {0, 1} for each eligible (drone, target) pair.
    """
    w = weights or {
        "time": 0.28,
        "energy": 0.25,
        "risk": 0.22,
        "priority": 0.35,
        "health": 0.15,
    }
    hazard_zones = hazard_zones or []

    eligible_drones = [
        d for d in drones if d.get("operational_status", d.get("status")) in ("Available", "Assigned", "In Flight")
    ]
    pending_targets = [
        t for t in targets if t.get("status", "pending") in ("pending", "assigned")
    ]

    raw_pairs: list[dict[str, Any]] = []
    for d in eligible_drones:
        d_pos = d.get("current_position") or {"lat": d.get("lat"), "lon": d.get("lon")}
        d_lat, d_lon = float(d_pos["lat"]), float(d_pos["lon"])
        d_batt = float(d.get("current_battery", d.get("battery_pct", 100.0)))
        d_speed = max(1.0, float(d.get("flight_speed", d.get("flight_speed_mps", 16.0))))
        d_range = float(d.get("max_range", d.get("max_range_m", 8500.0)))
        d_payload = float(d.get("payload_capacity", d.get("payload_capacity_kg", 2.5)))
        d_thermal = bool(d.get("thermal_capable", True))
        d_health = float(d.get("health_score", 0.95))

        for t in pending_targets:
            t_lat = float(t.get("latitude", t.get("lat")))
            t_lon = float(t.get("longitude", t.get("lon")))
            req = t.get("sensor_requirements") or {}
            thermal_req = bool(req.get("thermal", t.get("thermal_required", False)))
            if thermal_req and not d_thermal:
                continue

            dist_m = haversine_meters(d_lat, d_lon, t_lat, t_lon)
            ret_m = haversine_meters(t_lat, t_lon, float(base_station["lat"]), float(base_station["lon"]))
            if not has_sufficient_battery(
                d_batt,
                dist_m,
                ret_m,
                max_range_m=d_range,
                reserve_pct=15.0,
                payload_kg=d_payload,
                wind_speed_mps=wind_speed_mps,
            ):
                continue

            energy_pct = estimate_flight_energy_pct(
                dist_m, max_range_m=d_range, payload_kg=d_payload, wind_speed_mps=wind_speed_mps
            )
            travel_time_s = dist_m / d_speed
            mid_lat, mid_lon = (d_lat + t_lat) / 2.0, (d_lon + t_lon) / 2.0
            haz_mult = point_hazard_multiplier(mid_lat, mid_lon, hazard_zones)
            risk_score = min(1.0, (haz_mult - 1.0) / 2.5)
            priority = int(t.get("priority", 3))

            raw_pairs.append(
                {
                    "drone_id": d["id"],
                    "drone_name": d["drone_name"],
                    "target_id": t["id"],
                    "target_name": t["name"],
                    "distance_m": dist_m,
                    "travel_time_s": travel_time_s,
                    "energy_pct": energy_pct,
                    "risk_score": risk_score,
                    "priority": priority,
                    "health_score": d_health,
                }
            )

    # Keep qubit count bounded for real QAOA simulation
    if len(raw_pairs) > max_qubits:
        raw_pairs.sort(key=lambda p: (-p["priority"], p["distance_m"]))
        raw_pairs = raw_pairs[:max_qubits]

    max_time = max((p["travel_time_s"] for p in raw_pairs), default=1.0) or 1.0
    max_energy = max((p["energy_pct"] for p in raw_pairs), default=1.0) or 1.0

    pairs: list[CandidatePair] = []
    for idx, p in enumerate(raw_pairs):
        norm_time = p["travel_time_s"] / max_time
        norm_energy = p["energy_pct"] / max_energy
        norm_risk = p["risk_score"]
        norm_prio = p["priority"] / 5.0
        norm_health = p["health_score"]
        cost = (
            w["time"] * norm_time
            + w["energy"] * norm_energy
            + w["risk"] * norm_risk
            - w["priority"] * norm_prio
            - w["health"] * norm_health
        )
        pairs.append(
            CandidatePair(
                index=idx,
                var_name=f"x_{idx}",
                drone_id=p["drone_id"],
                drone_name=p["drone_name"],
                target_id=p["target_id"],
                target_name=p["target_name"],
                distance_m=round(p["distance_m"], 2),
                travel_time_s=round(p["travel_time_s"], 2),
                energy_pct=round(p["energy_pct"], 3),
                risk_score=round(p["risk_score"], 3),
                priority=p["priority"],
                health_score=round(p["health_score"], 3),
                cost=round(cost, 4),
            )
        )

    qp = QuadraticProgram(name="AeroQ_Mission_Assignment")
    for p in pairs:
        qp.binary_var(name=p.var_name)

    linear_obj = {p.var_name: p.cost for p in pairs}
    qp.minimize(linear=linear_obj)

    max_abs_cost = max((abs(p.cost) for p in pairs), default=1.0)
    penalty = round(max(2.0, max_abs_cost * 2.5), 3)

    # Constraint 1: Each target assigned to at most 1 drone (and incentivize coverage via linear/quadratic)
    target_groups: dict[str, list[CandidatePair]] = {}
    drone_groups: dict[str, list[CandidatePair]] = {}
    for p in pairs:
        target_groups.setdefault(p.target_id, []).append(p)
        drone_groups.setdefault(p.drone_id, []).append(p)

    for tid, group in target_groups.items():
        if len(group) >= 1:
            qp.linear_constraint(
                linear={p.var_name: 1 for p in group},
                sense="<=",
                rhs=1,
                name=f"target_unique_{tid}",
            )

    # Constraint 2: Each drone takes at most 1 target in current dispatch wave
    for did, group in drone_groups.items():
        if len(group) > 1:
            qp.linear_constraint(
                linear={p.var_name: 1 for p in group},
                sense="<=",
                rhs=1,
                name=f"drone_cap_{did}",
            )

    # Add coverage reward into linear objective so unassigned targets are penalized
    # relative to feasible assignments without breaking QUBO penalty scaling.
    for p in pairs:
        qp.objective.linear[p.var_name] = p.cost - penalty * 0.45

    conv = QuadraticProgramToQubo(penalty=penalty)
    qubo = conv.convert(qp)
    ising_op, ising_offset = qubo.to_ising()

    return MissionQuboProblem(
        pairs=pairs,
        drone_ids=list(drone_groups.keys()),
        target_ids=list(target_groups.keys()),
        penalty=penalty,
        quadratic_program=qp,
        qubo=qubo,
        ising_operator=ising_op,
        ising_offset=float(ising_offset),
        metadata={
            "num_decision_vars": len(pairs),
            "num_qubo_vars": qubo.get_num_binary_vars(),
            "slack_vars": qubo.get_num_binary_vars() - len(pairs),
            "penalty": penalty,
        },
    )
