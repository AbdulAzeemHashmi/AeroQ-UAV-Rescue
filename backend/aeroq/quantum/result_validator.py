"""Feasibility and objective validation for decoded mission assignments."""

from dataclasses import dataclass
from aeroq.quantum.qubo_builder import CandidatePair, MissionQuboProblem


@dataclass
class ValidationReport:
    feasible: bool
    violations: list[str]
    objective_score: float
    targets_covered: int
    total_distance_m: float
    total_energy_pct: float
    avg_risk: float


def validate_assignment(
    selected_pairs: list[CandidatePair],
    problem: MissionQuboProblem,
) -> ValidationReport:
    """Verify all hard constraints and compute true mission objective."""
    violations: list[str] = []
    seen_targets: set[str] = set()
    seen_drones: set[str] = set()

    for p in selected_pairs:
        if p.target_id in seen_targets:
            violations.append(f"Target {p.target_name} assigned to multiple drones.")
        seen_targets.add(p.target_id)

        if p.drone_id in seen_drones:
            violations.append(f"Drone {p.drone_name} assigned to multiple targets.")
        seen_drones.add(p.drone_id)

    total_cost = sum(p.cost for p in selected_pairs)
    total_dist = sum(p.distance_m for p in selected_pairs)
    total_energy = sum(p.energy_pct for p in selected_pairs)
    avg_risk = (
        sum(p.risk_score for p in selected_pairs) / len(selected_pairs)
        if selected_pairs
        else 0.0
    )

    return ValidationReport(
        feasible=len(violations) == 0,
        violations=violations,
        objective_score=round(total_cost, 4),
        targets_covered=len(seen_targets),
        total_distance_m=round(total_dist, 2),
        total_energy_pct=round(total_energy, 3),
        avg_risk=round(avg_risk, 3),
    )
