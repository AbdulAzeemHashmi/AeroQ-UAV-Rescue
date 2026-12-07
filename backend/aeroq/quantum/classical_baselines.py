"""Classical optimization baselines for honest benchmarking against QAOA."""

from dataclasses import dataclass
import math
import random
import time
from typing import Any

from aeroq.quantum.decoder import decode_decision_bitstring
from aeroq.quantum.qubo_builder import CandidatePair, MissionQuboProblem
from aeroq.quantum.result_validator import validate_assignment


@dataclass
class ClassicalResultPayload:
    algorithm_name: str
    feasible: bool
    objective_score: float
    targets_covered: int
    total_distance_m: float
    total_energy_pct: float
    execution_time_s: float
    bitstring: str
    assignments: list[dict[str, Any]]


def _to_payload(
    name: str,
    pairs: list[CandidatePair],
    bitstring: str,
    problem: MissionQuboProblem,
    elapsed: float,
) -> ClassicalResultPayload:
    report = validate_assignment(pairs, problem)
    return ClassicalResultPayload(
        algorithm_name=name,
        feasible=report.feasible,
        objective_score=report.objective_score,
        targets_covered=report.targets_covered,
        total_distance_m=report.total_distance_m,
        total_energy_pct=report.total_energy_pct,
        execution_time_s=round(elapsed, 6),
        bitstring=bitstring,
        assignments=[
            {
                "drone_id": p.drone_id,
                "drone_name": p.drone_name,
                "target_id": p.target_id,
                "target_name": p.target_name,
                "distance_m": p.distance_m,
                "energy_pct": p.energy_pct,
                "cost": p.cost,
            }
            for p in pairs
        ],
    )


def solve_greedy(problem: MissionQuboProblem) -> ClassicalResultPayload:
    """Greedy baseline: sort eligible pairs by lowest cost and assign without conflicts."""
    t0 = time.perf_counter()
    sorted_pairs = sorted(problem.pairs, key=lambda p: p.cost)
    used_drones: set[str] = set()
    used_targets: set[str] = set()
    chosen_indices: set[int] = set()
    chosen_pairs: list[CandidatePair] = []

    for p in sorted_pairs:
        if p.drone_id not in used_drones and p.target_id not in used_targets:
            used_drones.add(p.drone_id)
            used_targets.add(p.target_id)
            chosen_indices.add(p.index)
            chosen_pairs.append(p)

    bs = "".join("1" if i in chosen_indices else "0" for i in range(len(problem.pairs)))
    return _to_payload("Greedy", chosen_pairs, bs, problem, time.perf_counter() - t0)


def solve_exact_enumeration(problem: MissionQuboProblem) -> ClassicalResultPayload:
    """Exact brute-force enumeration over 2^n bitstrings (tractable for n <= 14)."""
    t0 = time.perf_counter()
    n = len(problem.pairs)
    if n > 14:
        return solve_greedy(problem)

    best_key = (1, float("inf"))
    best_bs = "0" * n
    best_pairs: list[CandidatePair] = []

    for mask in range(1 << n):
        bs = format(mask, f"0{n}b")
        pairs = decode_decision_bitstring(bs, problem)
        report = validate_assignment(pairs, problem)
        if not report.feasible:
            continue
        key = (-report.targets_covered, report.objective_score)
        if key < best_key:
            best_key = key
            best_bs = bs
            best_pairs = pairs

    return _to_payload("Exact_Enumeration", best_pairs, best_bs, problem, time.perf_counter() - t0)


def solve_simulated_annealing(
    problem: MissionQuboProblem,
    steps: int = 800,
    seed: int = 42,
) -> ClassicalResultPayload:
    """Classical simulated annealing heuristic over feasible/penalized bitstrings."""
    t0 = time.perf_counter()
    n = len(problem.pairs)
    if n == 0:
        return _to_payload("Simulated_Annealing", [], "", problem, time.perf_counter() - t0)

    rng = random.Random(seed)
    bits = [0] * n

    def energy(b: list[int]) -> float:
        bs = "".join(str(x) for x in b)
        pairs = decode_decision_bitstring(bs, problem)
        rep = validate_assignment(pairs, problem)
        if not rep.feasible:
            return 100.0 + len(rep.violations) * 20.0
        return rep.objective_score - rep.targets_covered * problem.penalty * 0.45

    curr_e = energy(bits)
    best_bits = list(bits)
    best_e = curr_e

    for step in range(1, steps + 1):
        temp = max(0.01, 2.0 * (1.0 - step / steps))
        idx = rng.randrange(n)
        bits[idx] ^= 1
        nxt_e = energy(bits)
        delta = nxt_e - curr_e
        if delta < 0 or rng.random() < math.exp(-delta / temp):
            curr_e = nxt_e
            if curr_e < best_e:
                best_e = curr_e
                best_bits = list(bits)
        else:
            bits[idx] ^= 1

    best_bs = "".join(str(x) for x in best_bits)
    best_pairs = decode_decision_bitstring(best_bs, problem)
    return _to_payload("Simulated_Annealing", best_pairs, best_bs, problem, time.perf_counter() - t0)
