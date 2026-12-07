"""Simulated UAV state, kinematics, and telemetry generator."""

from dataclasses import dataclass, field
import random
from aeroq.routing.energy_model import estimate_flight_energy_pct, haversine_meters


@dataclass
class SimulatedDrone:
    id: str
    drone_name: str
    lat: float
    lon: float
    battery_pct: float = 95.0
    flight_speed_mps: float = 16.0
    max_range_m: float = 8500.0
    payload_capacity_kg: float = 2.5
    thermal_capable: bool = True
    health_score: float = 0.98
    status: str = "Available"  # Available, Assigned, In Flight, Returning, Degraded, Critical, Offline

    assigned_target_id: str | None = None
    route: list[list[float]] = field(default_factory=list)
    route_index: int = 0
    total_distance_m: float = 0.0
    total_energy_used_pct: float = 0.0

    # Simulated sensor state
    motor_temperature: float = 44.0
    vibration: float = 0.14
    gps_drift: float = 0.45
    signal_strength: float = -58.0
    battery_voltage: float = 22.8
    motor_current: float = 14.5
    fault_mode: str | None = None  # None, "motor_degradation", "critical_failure"

    # Rolling telemetry history (sequence for GRU / Hybrid QGRU inference)
    telemetry_history: list[dict[str, float]] = field(default_factory=list)

    def record_telemetry(self, rng: random.Random) -> dict[str, float]:
        """Generate one simulated telemetry frame reflecting current state and any injected fault."""
        base_temp = 44.0 if self.status in ("Available", "Assigned") else 52.0
        base_vib = 0.14 if self.status in ("Available", "Assigned") else 0.22
        base_drift = 0.45
        base_sig = -58.0
        base_curr = 8.0 if self.status == "Available" else 16.5

        if self.fault_mode == "motor_degradation":
            base_temp += 26.0
            base_vib += 0.65
            base_curr += 7.5
            base_sig -= 8.0
        elif self.fault_mode == "critical_failure":
            base_temp += 44.0
            base_vib += 1.25
            base_drift += 3.8
            base_sig -= 22.0
            base_curr += 12.0

        self.motor_temperature = round(base_temp + rng.gauss(0, 1.4), 2)
        self.vibration = round(max(0.05, base_vib + rng.gauss(0, 0.04)), 3)
        self.gps_drift = round(max(0.1, base_drift + rng.gauss(0, 0.15)), 2)
        self.signal_strength = round(min(-35.0, base_sig + rng.gauss(0, 2.0)), 1)
        self.battery_voltage = round(18.6 + (self.battery_pct / 100.0) * 4.6 + rng.gauss(0, 0.06), 2)
        self.motor_current = round(max(2.0, base_curr + rng.gauss(0, 0.7)), 2)

        frame = {
            "battery_percentage": round(self.battery_pct, 2),
            "battery_voltage": self.battery_voltage,
            "motor_temperature": self.motor_temperature,
            "vibration": self.vibration,
            "gps_drift": self.gps_drift,
            "signal_strength": self.signal_strength,
            "motor_current": self.motor_current,
        }
        self.telemetry_history.append(frame)
        if len(self.telemetry_history) > 40:
            self.telemetry_history.pop(0)
        return frame

    def step_movement(self, dt_seconds: float, wind_speed_mps: float = 5.0) -> bool:
        """Advance drone along its planned route. Returns True if destination reached."""
        if self.status not in ("In Flight", "Returning") or not self.route:
            return False
        if self.route_index >= len(self.route):
            return True

        remaining_step_m = self.flight_speed_mps * dt_seconds
        while remaining_step_m > 0 and self.route_index < len(self.route):
            wp_lat, wp_lon = self.route[self.route_index]
            dist_to_wp = haversine_meters(self.lat, self.lon, wp_lat, wp_lon)
            if dist_to_wp <= remaining_step_m or dist_to_wp < 1e-3:
                self.lat, self.lon = wp_lat, wp_lon
                self.total_distance_m += dist_to_wp
                energy = estimate_flight_energy_pct(
                    dist_to_wp,
                    max_range_m=self.max_range_m,
                    payload_kg=self.payload_capacity_kg,
                    wind_speed_mps=wind_speed_mps,
                )
                self.battery_pct = max(0.0, round(self.battery_pct - energy, 3))
                self.total_energy_used_pct += energy
                remaining_step_m -= dist_to_wp
                self.route_index += 1
            else:
                frac = remaining_step_m / dist_to_wp
                self.lat += (wp_lat - self.lat) * frac
                self.lon += (wp_lon - self.lon) * frac
                self.total_distance_m += remaining_step_m
                energy = estimate_flight_energy_pct(
                    remaining_step_m,
                    max_range_m=self.max_range_m,
                    payload_kg=self.payload_capacity_kg,
                    wind_speed_mps=wind_speed_mps,
                )
                self.battery_pct = max(0.0, round(self.battery_pct - energy, 3))
                self.total_energy_used_pct += energy
                remaining_step_m = 0.0

        return self.route_index >= len(self.route)
