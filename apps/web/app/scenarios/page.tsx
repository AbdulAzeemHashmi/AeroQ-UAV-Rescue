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
        name: name || "Custom Islamabad Disaster Sector",
        disaster_type: disasterType,
        location_name: locationName || "Shakarparian Parade Ground, Islamabad",
        description: description || "User-configured disaster scenario.",
        configuration: {
          center: { lat: 33.686, lon: 73.0715 },
          bounds: { min_lat: 33.678, max_lat: 33.694, min_lon: 73.0615, max_lon: 73.0815 },
          base_station: { lat: 33.6805, lon: 73.0645 },
          wind_speed_mps: 6.0,
          obstacles: [],
          no_fly_zones: [],
          hazard_zones: [],
        },
        drones: [
          {
            drone_name: "UAV-C1",
            current_position: { lat: 33.6805, lon: 73.0645 },
            current_battery: 95,
            thermal_capable: true,
          },
          {
            drone_name: "UAV-C2",
            current_position: { lat: 33.6808, lon: 73.0649 },
            current_battery: 90,
            thermal_capable: true,
          },
        ],
        rescue_targets: [
          { name: "Target Alpha", latitude: 33.6898, longitude: 73.0705, priority: 5 },
          { name: "Target Beta", latitude: 33.6835, longitude: 73.0765, priority: 4 },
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
        <h1 className="text-2xl font-bold text-slate-900">Disaster Scenario Builder</h1>
        <p className="text-sm text-slate-600">
          Inspect deterministic sample scenarios or create custom disaster configurations.
        </p>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5 space-y-4 shadow-sm">
        <h2 className="font-semibold text-slate-900 flex items-center gap-2">
          <Plus className="w-4 h-4 text-cyan-600" />
          Create Custom Scenario
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Scenario Name (e.g., Islamabad Sector Quake)"
            className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-sm text-slate-900 placeholder:text-slate-400"
          />
          <select
            value={disasterType}
            onChange={(e) => setDisasterType(e.target.value)}
            className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-sm text-slate-900"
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
            className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-sm text-slate-900 placeholder:text-slate-400"
          />
        </div>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Scenario operational description..."
          rows={2}
          className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-sm text-slate-900 placeholder:text-slate-400"
        />
        <button
          onClick={() => createMut.mutate()}
          disabled={createMut.isPending}
          className="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-700 text-white font-semibold text-sm disabled:opacity-50 shadow-sm"
        >
          {createMut.isPending ? "Creating..." : "Create Scenario"}
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {(scenariosQ.data || []).map((s: any) => (
          <div key={s.id} className="rounded-xl border border-slate-200 bg-white p-5 space-y-2 shadow-sm">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold text-slate-900">{s.name}</h3>
              <span className="px-2 py-0.5 rounded bg-cyan-50 border border-cyan-200 text-cyan-800 font-mono text-xs">
                {s.disaster_type}
              </span>
            </div>
            <div className="text-xs text-slate-500">{s.location_name}</div>
            <p className="text-sm text-slate-600">{s.description}</p>
            <div className="pt-2 flex gap-4 text-xs text-slate-500 border-t border-slate-100">
              <span>Drones: <strong className="text-slate-900">{s.drones?.length ?? 0}</strong></span>
              <span>Targets: <strong className="text-slate-900">{s.rescue_targets?.length ?? 0}</strong></span>
              <span>Obstacles: <strong className="text-slate-900">{s.configuration?.obstacles?.length ?? 0}</strong></span>
              <span>NFZ: <strong className="text-slate-900">{s.configuration?.no_fly_zones?.length ?? 0}</strong></span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
