"use client";

import { useQuery } from "@tanstack/react-query";
import { Battery, Cpu, Plane, Radio } from "lucide-react";
import { ApiStatusBanner } from "@/components/layout/ApiStatusBanner";
import { api } from "@/lib/api";

export default function DronesPage() {
  const dronesQ = useQuery({ queryKey: ["drones"], queryFn: () => api.drones() });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Autonomous UAV Fleet</h1>
        <p className="text-sm text-slate-600">
          Simulated drone specifications, sensor capabilities, battery reserves, and health status.
        </p>
      </div>

      <ApiStatusBanner error={dronesQ.error} />
      {dronesQ.isLoading && <div className="text-sm text-slate-500">Loading drone fleet...</div>}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {(dronesQ.data || []).map((d: any) => (
          <div key={d.id} className="rounded-xl border border-slate-200 bg-white p-5 space-y-3 shadow-sm">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Plane className="w-4 h-4 text-cyan-600" />
                <span className="font-semibold text-slate-900">{d.drone_name}</span>
              </div>
              <span className="px-2 py-0.5 rounded-full text-xs bg-emerald-50 text-emerald-700 border border-emerald-200 font-medium">
                {d.operational_status}
              </span>
            </div>
            <div className="text-xs font-mono text-slate-500">{d.model_type}</div>
            <div className="grid grid-cols-2 gap-2 text-xs pt-2 border-t border-slate-100">
              <div className="flex items-center gap-1.5 text-slate-700">
                <Battery className="w-3.5 h-3.5 text-emerald-600" />
                Battery: <strong>{d.current_battery}%</strong>
              </div>
              <div className="flex items-center gap-1.5 text-slate-700">
                <Cpu className="w-3.5 h-3.5 text-cyan-600" />
                Health: <strong>{Math.round(d.health_score * 100)}%</strong>
              </div>
              <div className="text-slate-600">Speed: {d.flight_speed} m/s</div>
              <div className="text-slate-600">Range: {d.max_range} m</div>
              <div className="flex items-center gap-1.5 text-slate-600 col-span-2">
                <Radio className="w-3.5 h-3.5 text-amber-600" />
                Sensors: {d.camera_type} {d.thermal_capable ? "(Thermal)" : "(EO Only)"}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
