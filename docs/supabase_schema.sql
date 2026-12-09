-- AeroQ PostgreSQL / Supabase Schema
-- Paste into Supabase SQL Editor (https://supabase.com/dashboard/project/geczymltkrlvkhkdzhdq/sql)

CREATE TABLE IF NOT EXISTS scenarios (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    disaster_type VARCHAR(64) NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    location_name VARCHAR(160) NOT NULL,
    configuration JSONB NOT NULL DEFAULT '{}'::jsonb,
    status VARCHAR(32) NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_scenarios_disaster_type ON scenarios(disaster_type);
CREATE INDEX IF NOT EXISTS ix_scenarios_status ON scenarios(status);

CREATE TABLE IF NOT EXISTS drones (
    id VARCHAR(36) PRIMARY KEY,
    scenario_id VARCHAR(36) NOT NULL REFERENCES scenarios(id) ON DELETE CASCADE,
    drone_name VARCHAR(80) NOT NULL,
    model_type VARCHAR(80) NOT NULL DEFAULT 'AeroQ-Hex-X4',
    battery_capacity DOUBLE PRECISION NOT NULL DEFAULT 100.0,
    current_battery DOUBLE PRECISION NOT NULL DEFAULT 100.0,
    flight_speed DOUBLE PRECISION NOT NULL DEFAULT 15.0,
    max_range DOUBLE PRECISION NOT NULL DEFAULT 8000.0,
    payload_capacity DOUBLE PRECISION NOT NULL DEFAULT 2.5,
    camera_type VARCHAR(64) NOT NULL DEFAULT '4K-EO',
    thermal_capable BOOLEAN NOT NULL DEFAULT TRUE,
    health_score DOUBLE PRECISION NOT NULL DEFAULT 0.98,
    operational_status VARCHAR(32) NOT NULL DEFAULT 'Available',
    current_position JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_drones_scenario_id ON drones(scenario_id);
CREATE INDEX IF NOT EXISTS ix_drones_operational_status ON drones(operational_status);

CREATE TABLE IF NOT EXISTS rescue_targets (
    id VARCHAR(36) PRIMARY KEY,
    scenario_id VARCHAR(36) NOT NULL REFERENCES scenarios(id) ON DELETE CASCADE,
    name VARCHAR(120) NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    priority INTEGER NOT NULL DEFAULT 3,
    status VARCHAR(32) NOT NULL DEFAULT 'pending',
    sensor_requirements JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_rescue_targets_scenario_id ON rescue_targets(scenario_id);
CREATE INDEX IF NOT EXISTS ix_rescue_targets_status ON rescue_targets(status);

CREATE TABLE IF NOT EXISTS simulations (
    id VARCHAR(36) PRIMARY KEY,
    scenario_id VARCHAR(36) NOT NULL REFERENCES scenarios(id) ON DELETE CASCADE,
    simulation_name VARCHAR(160) NOT NULL,
    simulation_status VARCHAR(32) NOT NULL DEFAULT 'created',
    random_seed INTEGER NOT NULL DEFAULT 42,
    start_time TIMESTAMPTZ,
    end_time TIMESTAMPTZ,
    configuration JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS ix_simulations_scenario_id ON simulations(scenario_id);
CREATE INDEX IF NOT EXISTS ix_simulations_simulation_status ON simulations(simulation_status);

CREATE TABLE IF NOT EXISTS missions (
    id VARCHAR(36) PRIMARY KEY,
    drone_id VARCHAR(36) NOT NULL REFERENCES drones(id) ON DELETE CASCADE,
    target_id VARCHAR(36) NOT NULL REFERENCES rescue_targets(id) ON DELETE CASCADE,
    simulation_id VARCHAR(36) NOT NULL REFERENCES simulations(id) ON DELETE CASCADE,
    assignment_method VARCHAR(64) NOT NULL DEFAULT 'qaoa',
    status VARCHAR(32) NOT NULL DEFAULT 'assigned',
    assigned_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS ix_missions_simulation_id ON missions(simulation_id);
CREATE INDEX IF NOT EXISTS ix_missions_drone_id ON missions(drone_id);
CREATE INDEX IF NOT EXISTS ix_missions_target_id ON missions(target_id);

CREATE TABLE IF NOT EXISTS telemetry (
    id VARCHAR(36) PRIMARY KEY,
    drone_id VARCHAR(36) NOT NULL REFERENCES drones(id) ON DELETE CASCADE,
    simulation_id VARCHAR(36) NOT NULL REFERENCES simulations(id) ON DELETE CASCADE,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    battery_percentage DOUBLE PRECISION NOT NULL,
    motor_temperature DOUBLE PRECISION NOT NULL,
    vibration DOUBLE PRECISION NOT NULL,
    gps_drift DOUBLE PRECISION NOT NULL,
    signal_strength DOUBLE PRECISION NOT NULL,
    sensor_data JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS ix_telemetry_sim_drone_ts ON telemetry(simulation_id, drone_id, timestamp);

CREATE TABLE IF NOT EXISTS quantum_results (
    id VARCHAR(36) PRIMARY KEY,
    simulation_id VARCHAR(36) REFERENCES simulations(id) ON DELETE CASCADE,
    algorithm_name VARCHAR(64) NOT NULL,
    qubit_count INTEGER NOT NULL,
    qaoa_layers INTEGER NOT NULL DEFAULT 1,
    shots INTEGER NOT NULL DEFAULT 1024,
    objective_score DOUBLE PRECISION NOT NULL,
    best_bitstring VARCHAR(128) NOT NULL,
    assignments JSONB NOT NULL DEFAULT '{}'::jsonb,
    feasibility_status VARCHAR(32) NOT NULL DEFAULT 'FEASIBLE',
    execution_time DOUBLE PRECISION NOT NULL,
    backend_name VARCHAR(128) NOT NULL DEFAULT 'qiskit_statevector_sampler',
    configuration JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_quantum_results_created_at ON quantum_results(created_at);

CREATE TABLE IF NOT EXISTS ai_predictions (
    id VARCHAR(36) PRIMARY KEY,
    drone_id VARCHAR(36) NOT NULL REFERENCES drones(id) ON DELETE CASCADE,
    simulation_id VARCHAR(36) REFERENCES simulations(id) ON DELETE CASCADE,
    model_name VARCHAR(64) NOT NULL,
    prediction VARCHAR(32) NOT NULL,
    confidence DOUBLE PRECISION NOT NULL,
    prediction_probabilities JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_ai_predictions_created_at ON ai_predictions(created_at);

CREATE TABLE IF NOT EXISTS simulation_events (
    id VARCHAR(36) PRIMARY KEY,
    simulation_id VARCHAR(36) NOT NULL REFERENCES simulations(id) ON DELETE CASCADE,
    drone_id VARCHAR(36) REFERENCES drones(id) ON DELETE SET NULL,
    event_type VARCHAR(64) NOT NULL,
    description TEXT NOT NULL,
    event_data JSONB NOT NULL DEFAULT '{}'::jsonb,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_simulation_events_simulation_id ON simulation_events(simulation_id);
CREATE INDEX IF NOT EXISTS ix_simulation_events_timestamp ON simulation_events(timestamp);
