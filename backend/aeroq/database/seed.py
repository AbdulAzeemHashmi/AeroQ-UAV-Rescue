"""Deterministic seed script for AeroQ disaster scenarios, drones, and rescue targets."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from aeroq.database.base import Base
from aeroq.database.connection import SessionLocal, engine
from aeroq.database.models import Drone, RescueTarget, Scenario


SAMPLE_SCENARIOS = [
    {
        "id": "scn-earthquake-01",
        "name": "Shakarparian Parade Ground Earthquake",
        "disaster_type": "earthquake",
        "description": "Magnitude 6.8 urban earthquake at Shakarparian Parade Ground, Islamabad with collapsed structures, blocked corridors, and thermal-only trapped survivor signatures.",
        "location_name": "Shakarparian Parade Ground, Islamabad, Pakistan",
        "configuration": {
            "center": {"lat": 33.6860, "lon": 73.0715},
            "bounds": {"min_lat": 33.6780, "max_lat": 33.6940, "min_lon": 73.0615, "max_lon": 73.0815},
            "base_station": {"lat": 33.6805, "lon": 73.0645},
            "wind_speed_mps": 6.5,
            "visibility_km": 4.0,
            "obstacles": [
                {"id": "obs-1", "name": "Collapsed Parade Stand", "polygon": [[33.6840, 73.0685], [33.6852, 73.0685], [33.6852, 73.0705], [33.6840, 73.0705]]},
                {"id": "obs-2", "name": "Damaged Monument Pavilion", "polygon": [[33.6880, 73.0730], [33.6894, 73.0730], [33.6894, 73.0748], [33.6880, 73.0748]]},
            ],
            "no_fly_zones": [
                {"id": "nfz-1", "name": "Medevac Helipad Corridor", "polygon": [[33.6910, 73.0655], [33.6926, 73.0655], [33.6926, 73.0680], [33.6910, 73.0680]]},
            ],
            "hazard_zones": [
                {"id": "haz-1", "name": "Gas Main Rupture Plume", "risk_multiplier": 2.8, "polygon": [[33.6855, 73.0755], [33.6872, 73.0755], [33.6872, 73.0775], [33.6855, 73.0775]]},
            ],
        },
        "drones": [
            {"id": "drn-eq-01", "drone_name": "UAV-01 Falcon", "model_type": "AeroQ-Hex-X4", "current_battery": 96.0, "flight_speed": 18.0, "max_range": 9000.0, "payload_capacity": 2.5, "camera_type": "4K-EO+FLIR", "thermal_capable": True, "health_score": 0.98, "operational_status": "Available", "current_position": {"lat": 33.6805, "lon": 73.0645}},
            {"id": "drn-eq-02", "drone_name": "UAV-02 Osprey", "model_type": "AeroQ-Quad-T2", "current_battery": 88.0, "flight_speed": 16.0, "max_range": 8200.0, "payload_capacity": 2.0, "camera_type": "4K-EO+FLIR", "thermal_capable": True, "health_score": 0.94, "operational_status": "Available", "current_position": {"lat": 33.6808, "lon": 73.0649}},
            {"id": "drn-eq-03", "drone_name": "UAV-03 Kestrel", "model_type": "AeroQ-Hex-X4", "current_battery": 91.0, "flight_speed": 17.5, "max_range": 8800.0, "payload_capacity": 3.0, "camera_type": "4K-EO", "thermal_capable": False, "health_score": 0.97, "operational_status": "Available", "current_position": {"lat": 33.6802, "lon": 73.0647}},
            {"id": "drn-eq-04", "drone_name": "UAV-04 Merlin", "model_type": "AeroQ-Heavy-H6", "current_battery": 85.0, "flight_speed": 15.0, "max_range": 9500.0, "payload_capacity": 4.0, "camera_type": "4K-EO+FLIR", "thermal_capable": True, "health_score": 0.95, "operational_status": "Available", "current_position": {"lat": 33.6806, "lon": 73.0641}},
        ],
        "targets": [
            {"id": "tgt-eq-01", "name": "Parade Ground North Stand", "latitude": 33.6898, "longitude": 73.0705, "priority": 5, "sensor_requirements": {"thermal": True}},
            {"id": "tgt-eq-02", "name": "Zero Point Interchange", "latitude": 33.6922, "longitude": 73.0768, "priority": 4, "sensor_requirements": {"thermal": True}},
            {"id": "tgt-eq-03", "name": "Lotus Lake Sector", "latitude": 33.6835, "longitude": 73.0765, "priority": 3, "sensor_requirements": {"thermal": False}},
            {"id": "tgt-eq-04", "name": "Shakarparian Hills Trail", "latitude": 33.6882, "longitude": 73.0792, "priority": 5, "sensor_requirements": {"thermal": True}},
        ],
    },
    {
        "id": "scn-fire-01",
        "name": "Harbor Industrial Wildfire",
        "disaster_type": "urban_fire",
        "description": "Fast-moving urban-interface fire with dense smoke plumes and thermal hotspots.",
        "location_name": "Oakland Port Sector",
        "configuration": {
            "center": {"lat": 37.7950, "lon": -122.2800},
            "bounds": {"min_lat": 37.7880, "max_lat": 37.8020, "min_lon": -122.2900, "max_lon": -122.2700},
            "base_station": {"lat": 37.7895, "lon": -122.2880},
            "wind_speed_mps": 11.0,
            "visibility_km": 1.8,
            "obstacles": [
                {"id": "obs-f1", "name": "Crane Array", "polygon": [[37.7940, -122.2820], [37.7952, -122.2820], [37.7952, -122.2800], [37.7940, -122.2800]]},
            ],
            "no_fly_zones": [
                {"id": "nfz-f1", "name": "Aerial Tanker Drop Zone", "polygon": [[37.7975, -122.2845], [37.7995, -122.2845], [37.7995, -122.2815], [37.7975, -122.2815]]},
            ],
            "hazard_zones": [
                {"id": "haz-f1", "name": "Active Thermal Core", "risk_multiplier": 3.5, "polygon": [[37.7925, -122.2785], [37.7945, -122.2785], [37.7945, -122.2760], [37.7925, -122.2760]]},
            ],
        },
        "drones": [
            {"id": "drn-fr-01", "drone_name": "UAV-05 Ember", "model_type": "AeroQ-Hex-X4", "current_battery": 94.0, "flight_speed": 18.0, "max_range": 9000.0, "payload_capacity": 2.5, "camera_type": "4K-EO+FLIR", "thermal_capable": True, "health_score": 0.97, "operational_status": "Available", "current_position": {"lat": 37.7895, "lon": -122.2880}},
            {"id": "drn-fr-02", "drone_name": "UAV-06 Talon", "model_type": "AeroQ-Quad-T2", "current_battery": 89.0, "flight_speed": 17.0, "max_range": 8500.0, "payload_capacity": 2.0, "camera_type": "4K-EO+FLIR", "thermal_capable": True, "health_score": 0.95, "operational_status": "Available", "current_position": {"lat": 37.7898, "lon": -122.2876}},
            {"id": "drn-fr-03", "drone_name": "UAV-07 Nimbus", "model_type": "AeroQ-Heavy-H6", "current_battery": 90.0, "flight_speed": 15.5, "max_range": 9500.0, "payload_capacity": 4.0, "camera_type": "4K-EO+FLIR", "thermal_capable": True, "health_score": 0.96, "operational_status": "Available", "current_position": {"lat": 37.7892, "lon": -122.2882}},
        ],
        "targets": [
            {"id": "tgt-fr-01", "name": "Warehouse Dock 4", "latitude": 37.7965, "longitude": -122.2765, "priority": 5, "sensor_requirements": {"thermal": True}},
            {"id": "tgt-fr-02", "name": "Control Tower East", "latitude": 37.7990, "longitude": -122.2735, "priority": 4, "sensor_requirements": {"thermal": True}},
            {"id": "tgt-fr-03", "name": "Perimeter Gate B", "latitude": 37.7918, "longitude": -122.2740, "priority": 3, "sensor_requirements": {"thermal": False}},
        ],
    },
    {
        "id": "scn-flood-01",
        "name": "River Delta Flash Flood",
        "disaster_type": "flood",
        "description": "Levee breach flooding low-lying neighborhoods; rooftop evacuations required.",
        "location_name": "Sacramento River Basin",
        "configuration": {
            "center": {"lat": 38.5800, "lon": -121.5000},
            "bounds": {"min_lat": 38.5720, "max_lat": 38.5880, "min_lon": -121.5100, "max_lon": -121.4900},
            "base_station": {"lat": 38.5735, "lon": -121.5080},
            "wind_speed_mps": 9.0,
            "visibility_km": 3.2,
            "obstacles": [],
            "no_fly_zones": [
                {"id": "nfz-fl1", "name": "Power Line Corridor", "polygon": [[38.5780, -121.5040], [38.5792, -121.5040], [38.5792, -121.4980], [38.5780, -121.4980]]},
            ],
            "hazard_zones": [
                {"id": "haz-fl1", "name": "Substation Arcing Zone", "risk_multiplier": 2.4, "polygon": [[38.5820, -121.4970], [38.5835, -121.4970], [38.5835, -121.4950], [38.5820, -121.4950]]},
            ],
        },
        "drones": [
            {"id": "drn-fl-01", "drone_name": "UAV-08 Heron", "model_type": "AeroQ-Hex-X4", "current_battery": 95.0, "flight_speed": 17.0, "max_range": 9000.0, "payload_capacity": 3.0, "camera_type": "4K-EO+FLIR", "thermal_capable": True, "health_score": 0.99, "operational_status": "Available", "current_position": {"lat": 38.5735, "lon": -121.5080}},
            {"id": "drn-fl-02", "drone_name": "UAV-09 Swift", "model_type": "AeroQ-Quad-T2", "current_battery": 87.0, "flight_speed": 19.0, "max_range": 8000.0, "payload_capacity": 1.8, "camera_type": "4K-EO", "thermal_capable": False, "health_score": 0.94, "operational_status": "Available", "current_position": {"lat": 38.5738, "lon": -121.5078}},
            {"id": "drn-fl-03", "drone_name": "UAV-10 Albatross", "model_type": "AeroQ-Heavy-H6", "current_battery": 92.0, "flight_speed": 15.0, "max_range": 9800.0, "payload_capacity": 4.5, "camera_type": "4K-EO+FLIR", "thermal_capable": True, "health_score": 0.96, "operational_status": "Available", "current_position": {"lat": 38.5732, "lon": -121.5083}},
        ],
        "targets": [
            {"id": "tgt-fl-01", "name": "Elm St Rooftop", "latitude": 38.5830, "longitude": -121.5020, "priority": 5, "sensor_requirements": {"thermal": True}},
            {"id": "tgt-fl-02", "name": "Bridge Abutment South", "latitude": 38.5855, "longitude": -121.4945, "priority": 4, "sensor_requirements": {"thermal": False}},
            {"id": "tgt-fl-03", "name": "Pump Station 3", "latitude": 38.5765, "longitude": -121.4935, "priority": 3, "sensor_requirements": {"thermal": True}},
        ],
    },
    {
        "id": "scn-ind-01",
        "name": "Chemical Plant Containment Breach",
        "disaster_type": "industrial_accident",
        "description": "Industrial tank rupture with toxic vapor exclusion zones and trapped technicians.",
        "location_name": "Richmond Refinery Perimeter",
        "configuration": {
            "center": {"lat": 37.9350, "lon": -122.3800},
            "bounds": {"min_lat": 37.9280, "max_lat": 37.9420, "min_lon": -122.3900, "max_lon": -122.3700},
            "base_station": {"lat": 37.9295, "lon": -122.3880},
            "wind_speed_mps": 7.5,
            "visibility_km": 2.5,
            "obstacles": [
                {"id": "obs-i1", "name": "Storage Tank Farm", "polygon": [[37.9335, -122.3830], [37.9355, -122.3830], [37.9355, -122.3805], [37.9335, -122.3805]]},
            ],
            "no_fly_zones": [
                {"id": "nfz-i1", "name": "Flare Stack Exclusion", "polygon": [[37.9370, -122.3845], [37.9388, -122.3845], [37.9388, -122.3820], [37.9370, -122.3820]]},
            ],
            "hazard_zones": [
                {"id": "haz-i1", "name": "Vapor Dispersion Zone", "risk_multiplier": 3.0, "polygon": [[37.9345, -122.3780], [37.9368, -122.3780], [37.9368, -122.3755], [37.9345, -122.3755]]},
            ],
        },
        "drones": [
            {"id": "drn-in-01", "drone_name": "UAV-11 Sentinel", "model_type": "AeroQ-Hex-X4", "current_battery": 95.0, "flight_speed": 17.5, "max_range": 9200.0, "payload_capacity": 2.5, "camera_type": "4K-EO+FLIR", "thermal_capable": True, "health_score": 0.98, "operational_status": "Available", "current_position": {"lat": 37.9295, "lon": -122.3880}},
            {"id": "drn-in-02", "drone_name": "UAV-12 Vulture", "model_type": "AeroQ-Quad-T2", "current_battery": 86.0, "flight_speed": 16.5, "max_range": 8400.0, "payload_capacity": 2.0, "camera_type": "4K-EO+FLIR", "thermal_capable": True, "health_score": 0.93, "operational_status": "Available", "current_position": {"lat": 37.9298, "lon": -122.3877}},
            {"id": "drn-in-03", "drone_name": "UAV-13 Condor", "model_type": "AeroQ-Heavy-H6", "current_battery": 93.0, "flight_speed": 15.0, "max_range": 9600.0, "payload_capacity": 4.0, "camera_type": "4K-EO", "thermal_capable": False, "health_score": 0.97, "operational_status": "Available", "current_position": {"lat": 37.9292, "lon": -122.3884}},
        ],
        "targets": [
            {"id": "tgt-in-01", "name": "Control Bunker North", "latitude": 37.9392, "longitude": -122.3775, "priority": 5, "sensor_requirements": {"thermal": True}},
            {"id": "tgt-in-02", "name": "Loading Bay 2", "latitude": 37.9325, "longitude": -122.3735, "priority": 4, "sensor_requirements": {"thermal": False}},
            {"id": "tgt-in-03", "name": "Valve Manifold West", "latitude": 37.9375, "longitude": -122.3730, "priority": 4, "sensor_requirements": {"thermal": True}},
        ],
    },
]


def seed_database(db: Session | None = None) -> int:
    """Idempotently seed sample scenarios, drones, and rescue targets.

    Returns the number of newly inserted scenarios.
    """
    Base.metadata.create_all(bind=engine)
    own_session = db is None
    session = db or SessionLocal()
    inserted = 0
    try:
        for item in SAMPLE_SCENARIOS:
            existing = session.scalar(select(Scenario).where(Scenario.id == item["id"]))
            if existing is not None:
                # Upgrade legacy San Francisco seed to Shakarparian Parade Ground, Islamabad
                if existing.id == "scn-earthquake-01" and "San Francisco" in (existing.location_name or ""):
                    session.delete(existing)
                    session.flush()
                else:
                    continue
            scenario = Scenario(
                id=item["id"],
                name=item["name"],
                disaster_type=item["disaster_type"],
                description=item["description"],
                location_name=item["location_name"],
                configuration=item["configuration"],
                status="active",
            )
            session.add(scenario)
            for d in item["drones"]:
                session.add(Drone(scenario_id=scenario.id, **d))
            for t in item["targets"]:
                session.add(RescueTarget(scenario_id=scenario.id, **t))
            inserted += 1
        session.commit()
        return inserted
    finally:
        if own_session:
            session.close()


if __name__ == "__main__":
    count = seed_database()
    print(f"Seeded {count} new scenario(s).")
