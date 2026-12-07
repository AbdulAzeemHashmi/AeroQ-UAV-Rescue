"""End-to-end API and dynamic mission replanning integration tests."""

from fastapi.testclient import TestClient

from aeroq.main import app


def test_health_and_scenarios():
    with TestClient(app) as client:
        r = client.get("/api/health")
        assert r.status_code == 200
        data = r.json()
        assert data["database"] == "connected"
        assert data["quantum_module"] == "available"

        s = client.get("/api/scenarios")
        assert s.status_code == 200
        scenarios = s.json()
        assert len(scenarios) >= 4
        assert any(sc["id"] == "scn-earthquake-01" for sc in scenarios)


def test_full_simulation_and_dynamic_replanning():
    with TestClient(app) as client:
        # 1. Create simulation on earthquake scenario with QAOA dispatch
        res = client.post(
            "/api/simulations",
            json={
                "scenario_id": "scn-earthquake-01",
                "simulation_name": "Pytest Earthquake Integration",
                "random_seed": 42,
                "auto_dispatch": True,
                "assignment_method": "qaoa",
            },
        )
        assert res.status_code == 201
        payload = res.json()
        sim_id = payload["simulation_id"]
        assert len(payload["dispatch"]["assignments"]) >= 1

        # 2. Step simulation forward
        step1 = client.post(f"/api/simulations/{sim_id}/step")
        assert step1.status_code == 200
        assert step1.json()["tick"] == 1

        # 3. Inject fault on an assigned drone and step -> triggers AI detection & replanning
        assigned_drone = payload["dispatch"]["assignments"][0]["drone_id"]
        fault_res = client.post(
            f"/api/simulations/{sim_id}/inject-fault",
            json={"drone_id": assigned_drone, "fault_mode": "motor_degradation"},
        )
        assert fault_res.status_code == 200

        step2 = client.post(f"/api/simulations/{sim_id}/step")
        assert step2.status_code == 200
        state2 = step2.json()["state"]
        assert state2["failure_count"] >= 1
