# AeroQ Database Schema

## 1. Overview

AeroQ uses **PostgreSQL 16** with **SQLAlchemy 2.x**, **Alembic**, and **psycopg (v3)**. All timestamps are stored in UTC. Flexible telemetry payloads, QAOA configurations, and event metadata use PostgreSQL `JSONB`.

## 2. Entity-Relationship Diagram

```mermaid
erDiagram
    SCENARIOS ||--o{ DRONES : "has"
    SCENARIOS ||--o{ RESCUE_TARGETS : "contains"
    SCENARIOS ||--o{ SIMULATIONS : "runs"
    SIMULATIONS ||--o{ MISSIONS : "tracks"
    SIMULATIONS ||--o{ TELEMETRY : "records"
    SIMULATIONS ||--o{ QUANTUM_RESULTS : "logs"
    SIMULATIONS ||--o{ AI_PREDICTIONS : "logs"
    SIMULATIONS ||--o{ SIMULATION_EVENTS : "emits"
    DRONES ||--o{ MISSIONS : "assigned_to"
    DRONES ||--o{ TELEMETRY : "generates"
    DRONES ||--o{ AI_PREDICTIONS : "evaluated_by"
    DRONES ||--o{ SIMULATION_EVENTS : "involved_in"
    RESCUE_TARGETS ||--o{ MISSIONS : "target_of"
```

## 3. Tables

1. **`scenarios`**: `id` (UUID PK), `name`, `disaster_type` (`earthquake`, `urban_fire`, `flood`, `industrial_accident`), `description`, `location_name`, `configuration` (JSONB: bounds, obstacles, no-fly zones, hazard zones, weather), `status`, `created_at`, `updated_at`.
2. **`drones`**: `id` (UUID PK), `scenario_id` (FK -> `scenarios.id`), `drone_name`, `model_type`, `battery_capacity`, `current_battery`, `flight_speed`, `max_range`, `payload_capacity`, `camera_type`, `thermal_capable` (bool), `health_score`, `operational_status`, `current_position` (JSONB `{lat, lon}`), `created_at`.
3. **`rescue_targets`**: `id` (UUID PK), `scenario_id` (FK -> `scenarios.id`), `name`, `latitude`, `longitude`, `priority` (1-5), `status` (`pending`, `assigned`, `rescued`), `sensor_requirements` (JSONB), `created_at`.
4. **`simulations`**: `id` (UUID PK), `scenario_id` (FK -> `scenarios.id`), `simulation_name`, `simulation_status` (`created`, `running`, `paused`, `completed`, `failed`), `random_seed`, `start_time`, `end_time`, `configuration` (JSONB).
5. **`missions`**: `id` (UUID PK), `drone_id` (FK -> `drones.id`), `target_id` (FK -> `rescue_targets.id`), `simulation_id` (FK -> `simulations.id`), `assignment_method` (`qaoa`, `greedy`, `exact`, `simulated_annealing`), `status` (`assigned`, `in_progress`, `completed`, `reassigned`, `aborted`), `assigned_at`, `completed_at`.
6. **`telemetry`**: `id` (UUID PK), `drone_id` (FK -> `drones.id`), `simulation_id` (FK -> `simulations.id`), `timestamp`, `battery_percentage`, `motor_temperature`, `vibration`, `gps_drift`, `signal_strength`, `sensor_data` (JSONB).
7. **`quantum_results`**: `id` (UUID PK), `simulation_id` (FK -> `simulations.id`, nullable for standalone Quantum Lab runs), `algorithm_name`, `qubit_count`, `qaoa_layers`, `shots`, `objective_score`, `best_bitstring`, `assignments` (JSONB), `feasibility_status`, `execution_time`, `backend_name`, `configuration` (JSONB), `created_at`.
8. **`ai_predictions`**: `id` (UUID PK), `drone_id` (FK -> `drones.id`), `simulation_id` (FK -> `simulations.id`, nullable), `model_name` (`classical_gru`, `hybrid_quantum_gru`), `prediction` (`Normal`, `Degraded`, `Critical`), `confidence`, `prediction_probabilities` (JSONB), `created_at`.
9. **`simulation_events`**: `id` (UUID PK), `simulation_id` (FK -> `simulations.id`), `drone_id` (FK -> `drones.id`, nullable), `event_type`, `description`, `event_data` (JSONB), `timestamp`.

## 4. Indexing & Retention

- Indexes on foreign keys (`scenario_id`, `simulation_id`, `drone_id`, `target_id`) and `timestamp` / `created_at` columns.
- Telemetry is sampled at configurable simulation intervals (e.g., every 1 simulation tick = 2s simulated time) to avoid unbounded table growth.
