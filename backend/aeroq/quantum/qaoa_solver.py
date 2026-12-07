"""Real Qiskit QAOA solver for AeroQ mission assignment."""

from dataclasses import dataclass, field
import time
from typing import Any

from qiskit.primitives import StatevectorSampler
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_algorithms import QAOA
from qiskit_algorithms.optimizers import COBYLA, SPSA
from qiskit_algorithms.utils import algorithm_globals

from aeroq.quantum.circuit_builder import inspect_qaoa_circuit
from aeroq.quantum.decoder import decode_decision_bitstring
from aeroq.quantum.qubo_builder import CandidatePair, MissionQuboProblem
from aeroq.quantum.result_validator import ValidationReport, validate_assignment


@dataclass
class QAOAResultPayload:
    algorithm_name: str
    qubit_count: int
    decision_var_count: int
    qaoa_layers: int
    shots: int
    optimizer_name: str
    backend_name: str
    noise_enabled: bool
    best_bitstring: str
    top_sampled_bitstring: str
    feasibility_status: str
    violations: list[str]
    objective_score: float
    qubo_energy: float
    targets_covered: int
    total_distance_m: float
    total_energy_pct: float
    execution_time_s: float
    assignments: list[dict[str, Any]]
    measurement_distribution: list[dict[str, Any]]
    convergence_trace: list[float]
    circuit_info: dict[str, Any] = field(default_factory=dict)


def run_qaoa_optimization(
    problem: MissionQuboProblem,
    reps: int = 1,
    shots: int = 1024,
    optimizer_name: str = "COBYLA",
    maxiter: int = 60,
    seed: int = 42,
    use_aer: bool = False,
    noise_enabled: bool = False,
) -> QAOAResultPayload:
    """Execute QAOA on Qiskit StatevectorSampler or AerSimulator."""
    t0 = time.perf_counter()

    if problem.num_qubits == 0:
        return QAOAResultPayload(
            algorithm_name="QAOA",
            qubit_count=0,
            decision_var_count=0,
            qaoa_layers=reps,
            shots=shots,
            optimizer_name=optimizer_name,
            backend_name="none",
            noise_enabled=noise_enabled,
            best_bitstring="",
            top_sampled_bitstring="",
            feasibility_status="EMPTY",
            violations=["No eligible drone-target pairs available."],
            objective_score=0.0,
            qubo_energy=0.0,
            targets_covered=0,
            total_distance_m=0.0,
            total_energy_pct=0.0,
            execution_time_s=0.0,
            assignments=[],
            measurement_distribution=[],
            convergence_trace=[],
            circuit_info={"num_qubits": 0, "depth": 0, "gate_counts": {}, "diagram": ""},
        )

    algorithm_globals.random_seed = seed

    transpiler = None
    if noise_enabled or use_aer:
        from qiskit_aer import AerSimulator
        from qiskit_aer.primitives import SamplerV2 as AerSamplerV2
        from aeroq.quantum.noise_models import build_aer_noise_model

        if noise_enabled:
            noise_model = build_aer_noise_model()
            backend = AerSimulator(noise_model=noise_model, seed_simulator=seed)
            backend_name = "qiskit_aer_noisy_simulator"
        else:
            backend = AerSimulator(seed_simulator=seed)
            backend_name = "qiskit_aer_simulator"
        sampler = AerSamplerV2.from_backend(backend, default_shots=shots)
        transpiler = generate_preset_pass_manager(optimization_level=1, backend=backend)
    else:
        sampler = StatevectorSampler(seed=seed, default_shots=shots)
        backend_name = "qiskit_statevector_sampler"

    if optimizer_name.upper() == "SPSA":
        optimizer = SPSA(maxiter=maxiter)
    else:
        optimizer = COBYLA(maxiter=maxiter)

    convergence_trace: list[float] = []

    def _callback(eval_count: int, params: Any, mean: float, metadata: Any) -> None:
        convergence_trace.append(round(float(mean), 5))

    qaoa = QAOA(
        sampler=sampler,
        optimizer=optimizer,
        reps=reps,
        callback=_callback,
        transpiler=transpiler,
    )

    raw_result = qaoa.compute_minimum_eigenvalue(problem.ising_operator)
    elapsed = time.perf_counter() - t0

    # Extract measurement distribution (keys in Qiskit are little-endian bitstrings)
    eigenstate = raw_result.eigenstate or {}
    sorted_samples = sorted(eigenstate.items(), key=lambda kv: float(kv[1]), reverse=True)

    distribution_payload: list[dict[str, Any]] = []
    best_feasible_bitstring = ""
    best_feasible_report: ValidationReport | None = None
    best_feasible_pairs: list[CandidatePair] = []
    best_feasible_qubo_val = float("inf")

    top_sampled_bitstring = ""
    top_sampled_report: ValidationReport | None = None
    top_sampled_pairs: list[CandidatePair] = []

    for idx, (raw_bs, prob) in enumerate(sorted_samples):
        # Reverse bitstring to match x_0, x_1, ..., x_{n-1} ordering
        ordered_bs = raw_bs[::-1]
        dec_bs = ordered_bs[: len(problem.pairs)]
        pairs = decode_decision_bitstring(dec_bs, problem)
        report = validate_assignment(pairs, problem)
        x_vec = [int(ch) for ch in ordered_bs[: problem.num_qubits]]
        qubo_val = float(problem.qubo.objective.evaluate(x_vec))

        if idx == 0:
            top_sampled_bitstring = dec_bs
            top_sampled_report = report
            top_sampled_pairs = pairs

        if report.feasible and len(pairs) > 0:
            # Among feasible samples, pick lowest QUBO objective (or highest coverage + lowest cost)
            score_key = (-report.targets_covered, report.objective_score)
            best_key = (
                (-best_feasible_report.targets_covered, best_feasible_report.objective_score)
                if best_feasible_report is not None
                else (1, float("inf"))
            )
            if score_key < best_key:
                best_feasible_bitstring = dec_bs
                best_feasible_report = report
                best_feasible_pairs = pairs
                best_feasible_qubo_val = qubo_val

        if idx < 12:
            distribution_payload.append(
                {
                    "bitstring": dec_bs,
                    "probability": round(float(prob), 4),
                    "feasible": report.feasible,
                    "targets_covered": report.targets_covered,
                    "objective_score": report.objective_score,
                }
            )

    if best_feasible_report is not None:
        chosen_bs = best_feasible_bitstring
        chosen_report = best_feasible_report
        chosen_pairs = best_feasible_pairs
        chosen_qubo_val = best_feasible_qubo_val
        status = (
            "FEASIBLE"
            if top_sampled_report and top_sampled_report.feasible
            else "FEASIBLE_FROM_SAMPLES"
        )
    else:
        chosen_bs = top_sampled_bitstring
        chosen_report = top_sampled_report or validate_assignment([], problem)
        chosen_pairs = top_sampled_pairs
        chosen_qubo_val = 0.0
        status = "INFEASIBLE"

    circuit_info = inspect_qaoa_circuit(problem.ising_operator, reps=reps)

    return QAOAResultPayload(
        algorithm_name="QAOA",
        qubit_count=problem.num_qubits,
        decision_var_count=len(problem.pairs),
        qaoa_layers=reps,
        shots=shots,
        optimizer_name=optimizer_name,
        backend_name=backend_name,
        noise_enabled=noise_enabled,
        best_bitstring=chosen_bs,
        top_sampled_bitstring=top_sampled_bitstring,
        feasibility_status=status,
        violations=chosen_report.violations,
        objective_score=chosen_report.objective_score,
        qubo_energy=round(chosen_qubo_val, 4),
        targets_covered=chosen_report.targets_covered,
        total_distance_m=chosen_report.total_distance_m,
        total_energy_pct=chosen_report.total_energy_pct,
        execution_time_s=round(elapsed, 4),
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
            for p in chosen_pairs
        ],
        measurement_distribution=distribution_payload,
        convergence_trace=convergence_trace,
        circuit_info=circuit_info,
    )
