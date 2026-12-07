"""Tests for QUBO builder, QAOA execution, decoder, validator, and classical baselines."""

from aeroq.quantum.classical_baselines import (
    solve_exact_enumeration,
    solve_greedy,
    solve_simulated_annealing,
)
from aeroq.quantum.qaoa_solver import run_qaoa_optimization
from aeroq.quantum.qubo_builder import build_mission_qubo


def _tiny_problem():
    drones = [
        {
            "id": "d1",
            "drone_name": "UAV-01",
            "operational_status": "Available",
            "current_position": {"lat": 37.7535, "lon": -122.4280},
            "current_battery": 95.0,
            "flight_speed": 18.0,
            "max_range": 9000.0,
            "payload_capacity": 2.5,
            "thermal_capable": True,
            "health_score": 0.98,
        },
        {
            "id": "d2",
            "drone_name": "UAV-02",
            "operational_status": "Available",
            "current_position": {"lat": 37.7538, "lon": -122.4275},
            "current_battery": 90.0,
            "flight_speed": 16.0,
            "max_range": 8500.0,
            "payload_capacity": 2.0,
            "thermal_capable": True,
            "health_score": 0.95,
        },
    ]
    targets = [
        {
            "id": "t1",
            "name": "Target A",
            "latitude": 37.7610,
            "longitude": -122.4220,
            "priority": 5,
            "status": "pending",
            "sensor_requirements": {"thermal": True},
        },
        {
            "id": "t2",
            "name": "Target B",
            "latitude": 37.7570,
            "longitude": -122.4160,
            "priority": 4,
            "status": "pending",
            "sensor_requirements": {"thermal": False},
        },
    ]
    return build_mission_qubo(
        drones=drones,
        targets=targets,
        base_station={"lat": 37.7535, "lon": -122.4280},
        max_qubits=8,
    )


def test_qubo_and_classical_baselines():
    problem = _tiny_problem()
    assert len(problem.pairs) == 4
    assert problem.num_qubits >= 4

    exact = solve_exact_enumeration(problem)
    greedy = solve_greedy(problem)
    sa = solve_simulated_annealing(problem, seed=42)

    assert exact.feasible is True
    assert exact.targets_covered == 2
    assert greedy.feasible is True
    assert sa.feasible is True


def test_real_qaoa_execution():
    problem = _tiny_problem()
    res = run_qaoa_optimization(
        problem,
        reps=1,
        shots=512,
        optimizer_name="COBYLA",
        maxiter=30,
        seed=42,
        use_aer=False,
    )
    assert res.qubit_count == problem.num_qubits
    assert len(res.measurement_distribution) > 0
    assert res.feasibility_status in ("FEASIBLE", "FEASIBLE_FROM_SAMPLES")
    assert res.targets_covered >= 1
    assert res.circuit_info["depth"] > 0


def test_noisy_aer_qaoa_execution():
    problem = _tiny_problem()
    res = run_qaoa_optimization(
        problem,
        reps=1,
        shots=256,
        optimizer_name="COBYLA",
        maxiter=15,
        seed=42,
        use_aer=True,
        noise_enabled=True,
    )
    assert res.backend_name == "qiskit_aer_noisy_simulator"
    assert res.noise_enabled is True
    assert len(res.measurement_distribution) > 0
