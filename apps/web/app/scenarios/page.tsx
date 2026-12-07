"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Plus } from "lucide-react";
import { api } from "@/lib/api";

export default function ScenariosPage() {
  const qc = useQueryClient();
  const scenariosQ = useQuery({ queryKey: ["scenarios"], queryFn: api.scenarios });

  const [name, setName] = useState("");
  const [disasterType, setDisasterType] = useState("earthquake");
  const [locationName, setLocationName] = useState("");
  const [description, setDescription] = useState("");

  const createMut = useMutation({
    mutationFn: () =>
      api.createScenario({
        name: name || "Custom Disaster Sector",
        disaster_type: disasterType,
        location_name: locationName || "Sector Alpha",
        description: description || "User-configured disaster scenario.",
        configuration: {
          center: { lat: 37.76, lon: -122.42 },
          bounds: { min_lat: 37.752, max_lat: 37.768, min_lon: -122.43, max_lon: -122.41 },
          base_station: { lat: 37.7535, lon: -122.428 },
          wind_speed_mps: 6.0,
          obstacles: [],
          no_fly_zones: [],
          hazard_zones: [],
        },
        drones: [
          {
            drone_name: "UAV-C1",
            current_position: { lat: 37.7535, lon: -122.428 },
            current_battery: 95,
            thermal_capable: true,
          },
          {
            drone_name: "UAV-C2",
            current_position: { lat: 37.7538, lon: -122.4275 },
            current_battery: 90,
            thermal_capable: true,
          },
        ],
        rescue_targets: [
          { name: "Target Alpha", latitude: 37.762, longitude: -122.42, priority: 5 },
          { name: "Target Beta", latitude: 37.758, longitude: -122.415, priority: 4 },
        ],
      }),
    onSuccess: () => {
      setName("");
      setLocationName("");
      setDescription("");
      qc.invalidateQueries({ queryKey: ["scenarios"] });
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Disaster Scenario Builder</h1>
        <p className="text-sm text-slate-400">
          Inspect deterministic sample scenarios or create custom disaster configurations.
        </p>
      </div>

      <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-5 space-y-4">
        <h2 className="font-semibold text-white flex items-center gap-2">
          <Plus className="w-4 h-4 text-cyan-400" />
          Create Custom Scenario
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Scenario Name (e.g., Downtown Quake)"
            className="px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-sm text-white"
          />
          <select
            value={disasterType}
            onChange={(e) => setDisasterType(e.target.value)}
            className="px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-sm text-white"
          >
            <option value="earthquake">Earthquake</option>
            <option value="urban_fire">Urban Fire</option>
            <option value="flood">Flood</option>
            <option value="industrial_accident">Industrial Accident</option>
          </select>
          <input
            value={locationName}
            onChange={(e) => setLocationName(e.target.value)}
            placeholder="Location Name"
            className="px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-sm text-white"
          />
        </div>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Scenario operational description..."
          rows={2}
          className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-sm text-white"
        />
        <button
          onClick={() => createMut.mutate()}
          disabled={createMut.isPending}
          className="px-4 py-2 rounded-lg bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-semibold text-sm disabled:opacity-50"
        >
          {createMut.isPending ? "Creating..." : "Create Scenario"}
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {(scenariosQ.data || []).map((s: any) => (
          <div key={s.id} className="rounded-xl border border-slate-800 bg-[#0b1120] p-5 space-y-2">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold text-white">{s.name}</h3>
              <span className="px-2 py-0.5 rounded bg-cyan-500/10 text-cyan-300 font-mono text-xs">
                {s.disaster_type}
              </span>
            </div>
            <div className="text-xs text-slate-400">{s.location_name}</div>
            <p className="text-sm text-slate-300">{s.description}</p>
            <div className="pt-2 flex gap-4 text-xs text-slate-400 border-t border-slate-800/80">
              <span>Drones: <strong className="text-white">{s.drones?.length ?? 0}</strong></span>
              <span>Targets: <strong className="text-white">{s.rescue_targets?.length ?? 0}</strong></span>
              <span>Obstacles: <strong className="text-white">{s.configuration?.obstacles?.length ?? 0}</strong></span>
              <span>NFZ: <strong className="text-white">{s.configuration?.no_fly_zones?.length ?? 0}</strong></span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
