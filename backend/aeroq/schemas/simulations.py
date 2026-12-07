"""Pydantic schemas for Simulation, Quantum, AI, and Routing endpoints."""

from typing import Any
from pydantic import BaseModel, Field


class SimulationCreateRequest(BaseModel):
    scenario_id: str
    simulation_name: str | None = None
    random_seed: int = Field(default=42, ge=0)
    auto_dispatch: bool = True
    assignment_method: str = Field(default="qaoa", pattern="^(qaoa|greedy)$")


class FaultInjectRequest(BaseModel):
    drone_id: str
    fault_mode: str = Field(default="motor_degradation", pattern="^(motor_degradation|critical_failure)$")


class SpeedUpdateRequest(BaseModel):
    speed_multiplier: float = Field(default=1.0, ge=0.25, le=10.0)


class QuantumOptimizeRequest(BaseModel):
    scenario_id: str = "scn-earthquake-01"
    reps: int = Field(default=1, ge=1, le=5)
    shots: int = Field(default=1024, ge=64, le=8192)
    optimizer_name: str = Field(default="COBYLA", pattern="^(COBYLA|SPSA)$")
    maxiter: int = Field(default=50, ge=10, le=200)
    seed: int = Field(default=42, ge=0)
    use_aer: bool = False
    noise_enabled: bool = False
    max_qubits: int = Field(default=8, ge=2, le=12)


class AITrainRequest(BaseModel):
    num_episodes: int = Field(default=180, ge=60, le=600)
    epochs: int = Field(default=12, ge=2, le=40)
    seed: int = Field(default=42, ge=0)


class AIPredictRequest(BaseModel):
    drone_id: str | None = None
    model_type: str = Field(default="hybrid_quantum_gru", pattern="^(classical_gru|hybrid_quantum_gru)$")
    telemetry_sequence: list[dict[str, float]] = Field(..., min_length=1)


class RoutePlanRequest(BaseModel):
    scenario_id: str = "scn-earthquake-01"
    start_lat: float
    start_lon: float
    end_lat: float
    end_lon: float
    flight_speed_mps: float = 16.0
    max_range_m: float = 8500.0
