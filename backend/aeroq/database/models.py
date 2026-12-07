"""SQLAlchemy 2.x ORM models for AeroQ."""

import uuid
from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from aeroq.database.base import Base, JSONVariant, utc_now


def _uuid() -> str:
    return str(uuid.uuid4())


class Scenario(Base):
    __tablename__ = "scenarios"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    disaster_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    location_name: Mapped[str] = mapped_column(String(160), nullable=False)
    configuration: Mapped[dict] = mapped_column(JSONVariant, default=dict)
    status: Mapped[str] = mapped_column(String(32), default="active", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )

    drones: Mapped[list["Drone"]] = relationship(
        back_populates="scenario", cascade="all, delete-orphan"
    )
    rescue_targets: Mapped[list["RescueTarget"]] = relationship(
        back_populates="scenario", cascade="all, delete-orphan"
    )
    simulations: Mapped[list["Simulation"]] = relationship(
        back_populates="scenario", cascade="all, delete-orphan"
    )


class Drone(Base):
    __tablename__ = "drones"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    scenario_id: Mapped[str] = mapped_column(
        ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False, index=True
    )
    drone_name: Mapped[str] = mapped_column(String(80), nullable=False)
    model_type: Mapped[str] = mapped_column(String(80), default="AeroQ-Hex-X4")
    battery_capacity: Mapped[float] = mapped_column(Float, default=100.0)
    current_battery: Mapped[float] = mapped_column(Float, default=100.0)
    flight_speed: Mapped[float] = mapped_column(Float, default=15.0)
    max_range: Mapped[float] = mapped_column(Float, default=8000.0)
    payload_capacity: Mapped[float] = mapped_column(Float, default=2.5)
    camera_type: Mapped[str] = mapped_column(String(64), default="4K-EO")
    thermal_capable: Mapped[bool] = mapped_column(Boolean, default=True)
    health_score: Mapped[float] = mapped_column(Float, default=0.98)
    operational_status: Mapped[str] = mapped_column(String(32), default="Available", index=True)
    current_position: Mapped[dict] = mapped_column(JSONVariant, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    scenario: Mapped["Scenario"] = relationship(back_populates="drones")
    missions: Mapped[list["Mission"]] = relationship(
        back_populates="drone", cascade="all, delete-orphan"
    )
    telemetry_records: Mapped[list["Telemetry"]] = relationship(
        back_populates="drone", cascade="all, delete-orphan"
    )
    ai_predictions: Mapped[list["AIPrediction"]] = relationship(
        back_populates="drone", cascade="all, delete-orphan"
    )


class RescueTarget(Base):
    __tablename__ = "rescue_targets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    scenario_id: Mapped[str] = mapped_column(
        ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=3)
    status: Mapped[str] = mapped_column(String(32), default="pending", index=True)
    sensor_requirements: Mapped[dict] = mapped_column(JSONVariant, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    scenario: Mapped["Scenario"] = relationship(back_populates="rescue_targets")
    missions: Mapped[list["Mission"]] = relationship(
        back_populates="target", cascade="all, delete-orphan"
    )


class Simulation(Base):
    __tablename__ = "simulations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    scenario_id: Mapped[str] = mapped_column(
        ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False, index=True
    )
    simulation_name: Mapped[str] = mapped_column(String(160), nullable=False)
    simulation_status: Mapped[str] = mapped_column(String(32), default="created", index=True)
    random_seed: Mapped[int] = mapped_column(Integer, default=42)
    start_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    end_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    configuration: Mapped[dict] = mapped_column(JSONVariant, default=dict)

    scenario: Mapped["Scenario"] = relationship(back_populates="simulations")
    missions: Mapped[list["Mission"]] = relationship(
        back_populates="simulation", cascade="all, delete-orphan"
    )
    telemetry_records: Mapped[list["Telemetry"]] = relationship(
        back_populates="simulation", cascade="all, delete-orphan"
    )
    quantum_results: Mapped[list["QuantumResult"]] = relationship(
        back_populates="simulation", cascade="all, delete-orphan"
    )
    ai_predictions: Mapped[list["AIPrediction"]] = relationship(
        back_populates="simulation", cascade="all, delete-orphan"
    )
    events: Mapped[list["SimulationEvent"]] = relationship(
        back_populates="simulation", cascade="all, delete-orphan"
    )


class Mission(Base):
    __tablename__ = "missions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    drone_id: Mapped[str] = mapped_column(
        ForeignKey("drones.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_id: Mapped[str] = mapped_column(
        ForeignKey("rescue_targets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    simulation_id: Mapped[str] = mapped_column(
        ForeignKey("simulations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    assignment_method: Mapped[str] = mapped_column(String(64), default="qaoa")
    status: Mapped[str] = mapped_column(String(32), default="assigned", index=True)
    assigned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    drone: Mapped["Drone"] = relationship(back_populates="missions")
    target: Mapped["RescueTarget"] = relationship(back_populates="missions")
    simulation: Mapped["Simulation"] = relationship(back_populates="missions")


class Telemetry(Base):
    __tablename__ = "telemetry"
    __table_args__ = (Index("ix_telemetry_sim_drone_ts", "simulation_id", "drone_id", "timestamp"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    drone_id: Mapped[str] = mapped_column(
        ForeignKey("drones.id", ondelete="CASCADE"), nullable=False, index=True
    )
    simulation_id: Mapped[str] = mapped_column(
        ForeignKey("simulations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
    battery_percentage: Mapped[float] = mapped_column(Float, nullable=False)
    motor_temperature: Mapped[float] = mapped_column(Float, nullable=False)
    vibration: Mapped[float] = mapped_column(Float, nullable=False)
    gps_drift: Mapped[float] = mapped_column(Float, nullable=False)
    signal_strength: Mapped[float] = mapped_column(Float, nullable=False)
    sensor_data: Mapped[dict] = mapped_column(JSONVariant, default=dict)

    drone: Mapped["Drone"] = relationship(back_populates="telemetry_records")
    simulation: Mapped["Simulation"] = relationship(back_populates="telemetry_records")


class QuantumResult(Base):
    __tablename__ = "quantum_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    simulation_id: Mapped[str | None] = mapped_column(
        ForeignKey("simulations.id", ondelete="CASCADE"), nullable=True, index=True
    )
    algorithm_name: Mapped[str] = mapped_column(String(64), nullable=False)
    qubit_count: Mapped[int] = mapped_column(Integer, nullable=False)
    qaoa_layers: Mapped[int] = mapped_column(Integer, default=1)
    shots: Mapped[int] = mapped_column(Integer, default=1024)
    objective_score: Mapped[float] = mapped_column(Float, nullable=False)
    best_bitstring: Mapped[str] = mapped_column(String(128), nullable=False)
    assignments: Mapped[dict] = mapped_column(JSONVariant, default=dict)
    feasibility_status: Mapped[str] = mapped_column(String(32), default="FEASIBLE")
    execution_time: Mapped[float] = mapped_column(Float, nullable=False)
    backend_name: Mapped[str] = mapped_column(String(128), default="qiskit_statevector_sampler")
    configuration: Mapped[dict] = mapped_column(JSONVariant, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)

    simulation: Mapped["Simulation | None"] = relationship(back_populates="quantum_results")


class AIPrediction(Base):
    __tablename__ = "ai_predictions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    drone_id: Mapped[str] = mapped_column(
        ForeignKey("drones.id", ondelete="CASCADE"), nullable=False, index=True
    )
    simulation_id: Mapped[str | None] = mapped_column(
        ForeignKey("simulations.id", ondelete="CASCADE"), nullable=True, index=True
    )
    model_name: Mapped[str] = mapped_column(String(64), nullable=False)
    prediction: Mapped[str] = mapped_column(String(32), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    prediction_probabilities: Mapped[dict] = mapped_column(JSONVariant, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)

    drone: Mapped["Drone"] = relationship(back_populates="ai_predictions")
    simulation: Mapped["Simulation | None"] = relationship(back_populates="ai_predictions")


class SimulationEvent(Base):
    __tablename__ = "simulation_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    simulation_id: Mapped[str] = mapped_column(
        ForeignKey("simulations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    drone_id: Mapped[str | None] = mapped_column(
        ForeignKey("drones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    event_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    event_data: Mapped[dict] = mapped_column(JSONVariant, default=dict)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)

    simulation: Mapped["Simulation"] = relationship(back_populates="events")
