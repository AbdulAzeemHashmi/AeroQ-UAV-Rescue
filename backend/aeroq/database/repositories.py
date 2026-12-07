"""Repository classes for database CRUD operations."""

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from aeroq.database.models import (
    AIPrediction,
    Drone,
    Mission,
    QuantumResult,
    RescueTarget,
    Scenario,
    Simulation,
    SimulationEvent,
    Telemetry,
)


class ScenarioRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_all(self) -> list[Scenario]:
        stmt = (
            select(Scenario)
            .options(selectinload(Scenario.drones), selectinload(Scenario.rescue_targets))
            .order_by(Scenario.created_at.desc())
        )
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, scenario_id: str) -> Scenario | None:
        stmt = (
            select(Scenario)
            .where(Scenario.id == scenario_id)
            .options(selectinload(Scenario.drones), selectinload(Scenario.rescue_targets))
        )
        return self.db.scalar(stmt)

    def create(self, scenario: Scenario) -> Scenario:
        self.db.add(scenario)
        self.db.commit()
        self.db.refresh(scenario)
        return scenario

    def delete(self, scenario: Scenario) -> None:
        self.db.delete(scenario)
        self.db.commit()


class DroneRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_all(self, scenario_id: str | None = None) -> list[Drone]:
        stmt = select(Drone).order_by(Drone.drone_name.asc())
        if scenario_id:
            stmt = stmt.where(Drone.scenario_id == scenario_id)
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, drone_id: str) -> Drone | None:
        return self.db.get(Drone, drone_id)

    def get_telemetry(self, drone_id: str, limit: int = 100) -> list[Telemetry]:
        stmt = (
            select(Telemetry)
            .where(Telemetry.drone_id == drone_id)
            .order_by(Telemetry.timestamp.desc())
            .limit(limit)
        )
        return list(self.db.scalars(stmt).all())


class SimulationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_all(self) -> list[Simulation]:
        stmt = select(Simulation).order_by(Simulation.start_time.desc().nullslast())
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, simulation_id: str) -> Simulation | None:
        stmt = (
            select(Simulation)
            .where(Simulation.id == simulation_id)
            .options(
                selectinload(Simulation.missions),
                selectinload(Simulation.events),
            )
        )
        return self.db.scalar(stmt)

    def create(self, simulation: Simulation) -> Simulation:
        self.db.add(simulation)
        self.db.commit()
        self.db.refresh(simulation)
        return simulation


class QuantumResultRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_all(self, limit: int = 50) -> list[QuantumResult]:
        stmt = select(QuantumResult).order_by(QuantumResult.created_at.desc()).limit(limit)
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, result_id: str) -> QuantumResult | None:
        return self.db.get(QuantumResult, result_id)

    def create(self, record: QuantumResult) -> QuantumResult:
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record


class AIPredictionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_recent(self, limit: int = 50) -> list[AIPrediction]:
        stmt = select(AIPrediction).order_by(AIPrediction.created_at.desc()).limit(limit)
        return list(self.db.scalars(stmt).all())

    def create(self, record: AIPrediction) -> AIPrediction:
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record
