"""Pydantic schemas for Scenario and Drone APIs."""

from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class DroneCreate(BaseModel):
    drone_name: str = Field(..., min_length=2, max_length=80)
    model_type: str = "AeroQ-Hex-X4"
    current_battery: float = Field(default=95.0, ge=0.0, le=100.0)
    flight_speed: float = Field(default=16.0, gt=0.0, le=50.0)
    max_range: float = Field(default=8500.0, gt=100.0)
    payload_capacity: float = Field(default=2.5, ge=0.0)
    camera_type: str = "4K-EO+FLIR"
    thermal_capable: bool = True
    current_position: dict[str, float]


class TargetCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    priority: int = Field(default=3, ge=1, le=5)
    sensor_requirements: dict[str, Any] = Field(default_factory=dict)


class ScenarioCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=160)
    disaster_type: str = Field(..., pattern="^(earthquake|urban_fire|flood|industrial_accident)$")
    description: str = ""
    location_name: str = Field(..., min_length=2, max_length=160)
    configuration: dict[str, Any] = Field(default_factory=dict)
    drones: list[DroneCreate] = Field(default_factory=list)
    rescue_targets: list[TargetCreate] = Field(default_factory=list)


class ScenarioOut(BaseModel):
    id: str
    name: str
    disaster_type: str
    description: str
    location_name: str
    configuration: dict[str, Any]
    status: str
    created_at: datetime
    drones: list[dict[str, Any]] = Field(default_factory=list)
    rescue_targets: list[dict[str, Any]] = Field(default_factory=list)
