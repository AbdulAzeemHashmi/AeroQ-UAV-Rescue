-- ============================================================================
-- AeroQ PostgreSQL / Supabase Complete Schema + Sample Seed Script
-- Paste into: https://supabase.com/dashboard/project/geczymltkrlvkhkdzhdq/sql/new
-- ============================================================================

-- 1. SCENARIOS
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

-- 2. DRONES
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

-- 3. RESCUE TARGETS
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

-- 4. SIMULATIONS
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

-- 5. MISSIONS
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

-- 6. TELEMETRY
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

-- 7. QUANTUM RESULTS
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

-- 8. AI PREDICTIONS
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

-- 9. SIMULATION EVENTS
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

-- ============================================================================
-- SEED DATA: Shakarparian Parade Ground, Islamabad, Pakistan (Earthquake)
-- ============================================================================
INSERT INTO scenarios (id, name, disaster_type, description, location_name, configuration, status)
VALUES (
    'scn-earthquake-01',
    'Shakarparian Parade Ground Earthquake',
    'earthquake',
    'Magnitude 6.8 urban earthquake at Shakarparian Parade Ground, Islamabad with collapsed structures, blocked corridors, and thermal-only trapped survivor signatures.',
    'Shakarparian Parade Ground, Islamabad, Pakistan',
    '{
      "center": {"lat": 33.6860, "lon": 73.0715},
      "bounds": {"min_lat": 33.6780, "max_lat": 33.6940, "min_lon": 73.0615, "max_lon": 73.0815},
      "base_station": {"lat": 33.6805, "lon": 73.0645},
      "wind_speed_mps": 6.5,
      "visibility_km": 4.0,
      "obstacles": [
        {"id": "obs-1", "name": "Collapsed Parade Stand", "polygon": [[33.6840, 73.0685], [33.6852, 73.0685], [33.6852, 73.0705], [33.6840, 73.0705]]},
        {"id": "obs-2", "name": "Damaged Monument Pavilion", "polygon": [[33.6880, 73.0730], [33.6894, 73.0730], [33.6894, 73.0748], [33.6880, 73.0748]]}
      ],
      "no_fly_zones": [
        {"id": "nfz-1", "name": "Medevac Helipad Corridor", "polygon": [[33.6910, 73.0655], [33.6926, 73.0655], [33.6926, 73.0680], [33.6910, 73.0680]]}
      ],
      "hazard_zones": [
        {"id": "haz-1", "name": "Gas Main Rupture Plume", "risk_multiplier": 2.8, "polygon": [[33.6855, 73.0755], [33.6872, 73.0755], [33.6872, 73.0775], [33.6855, 73.0775]]}
      ]
    }'::jsonb,
    'active'
)
ON CONFLICT (id) DO NOTHING;

INSERT INTO drones (id, scenario_id, drone_name, model_type, current_battery, flight_speed, max_range, payload_capacity, camera_type, thermal_capable, health_score, operational_status, current_position)
VALUES
    ('drn-eq-01', 'scn-earthquake-01', 'UAV-01 Falcon', 'AeroQ-Hex-X4', 96.0, 18.0, 9000.0, 2.5, '4K-EO+FLIR', TRUE, 0.98, 'Available', '{"lat": 33.6805, "lon": 73.0645}'::jsonb),
    ('drn-eq-02', 'scn-earthquake-01', 'UAV-02 Osprey', 'AeroQ-Quad-T2', 88.0, 16.0, 8200.0, 2.0, '4K-EO+FLIR', TRUE, 0.94, 'Available', '{"lat": 33.6808, "lon": 73.0649}'::jsonb),
    ('drn-eq-03', 'scn-earthquake-01', 'UAV-03 Kestrel', 'AeroQ-Hex-X4', 91.0, 17.5, 8800.0, 3.0, '4K-EO', FALSE, 0.97, 'Available', '{"lat": 33.6802, "lon": 73.0647}'::jsonb),
    ('drn-eq-04', 'scn-earthquake-01', 'UAV-04 Merlin', 'AeroQ-Heavy-H6', 85.0, 15.0, 9500.0, 4.0, '4K-EO+FLIR', TRUE, 0.95, 'Available', '{"lat": 33.6806, "lon": 73.0641}'::jsonb)
ON CONFLICT (id) DO NOTHING;

INSERT INTO rescue_targets (id, scenario_id, name, latitude, longitude, priority, status, sensor_requirements)
VALUES
    ('tgt-eq-01', 'scn-earthquake-01', 'Parade Ground North Stand', 33.6898, 73.0705, 5, 'pending', '{"thermal": true}'::jsonb),
    ('tgt-eq-02', 'scn-earthquake-01', 'Zero Point Interchange', 33.6922, 73.0768, 4, 'pending', '{"thermal": true}'::jsonb),
    ('tgt-eq-03', 'scn-earthquake-01', 'Lotus Lake Sector', 33.6835, 73.0765, 3, 'pending', '{"thermal": false}'::jsonb),
    ('tgt-eq-04', 'scn-earthquake-01', 'Shakarparian Hills Trail', 33.6882, 73.0792, 5, 'pending', '{"thermal": true}'::jsonb)
ON CONFLICT (id) DO NOTHING;
