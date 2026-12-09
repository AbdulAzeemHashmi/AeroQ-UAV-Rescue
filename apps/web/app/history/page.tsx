"use client";

import { useQuery } from "@tanstack/react-query";
import { History } from "lucide-react";
import { api } from "@/lib/api";

export default function SimulationHistoryPage() {
  const simsQ = useQuery({ queryKey: ["simulations"], queryFn: api.simulations });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <History className="w-6 h-6 text-cyan-600" />
          Simulation History
        </h1>
        <p className="text-sm text-slate-600">
          Logged simulation runs, scenario bindings, random seeds, and completion status.
        </p>
      </div>

      {simsQ.isError && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
          Failed to load simulation history. Ensure the FastAPI backend is running.
        </div>
      )}

      <div className="rounded-xl border border-slate-200 bg-white p-5 overflow-x-auto shadow-sm">
        {simsQ.isLoading ? (
          <div className="text-sm text-slate-500">Loading simulation runs...</div>
        ) : (simsQ.data || []).length === 0 ? (
          <div className="text-sm text-slate-500">
            No simulation runs recorded yet. Launch a swarm in Live Simulation.
          </div>
        ) : (
          <table className="w-full text-sm text-left">
            <thead className="text-xs uppercase text-slate-500 border-b border-slate-200">
              <tr>
                <th className="py-2.5 pr-4">Run Name</th>
                <th className="py-2.5 pr-4">Scenario ID</th>
                <th className="py-2.5 pr-4">Status</th>
                <th className="py-2.5 pr-4">Seed</th>
                <th className="py-2.5 pr-4">In-Memory</th>
                <th className="py-2.5 pr-4">Started (UTC)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {(simsQ.data || []).map((s: any) => (
                <tr key={s.id} className="hover:bg-slate-50">
                  <td className="py-2.5 pr-4 font-medium text-slate-900">{s.simulation_name}</td>
                  <td className="py-2.5 pr-4 font-mono text-xs text-cyan-700">{s.scenario_id}</td>
                  <td className="py-2.5 pr-4">
                    <span className="px-2 py-0.5 rounded bg-slate-100 border border-slate-200 text-xs text-slate-700">
                      {s.simulation_status}
                    </span>
                  </td>
                  <td className="py-2.5 pr-4 font-mono text-xs text-slate-700">{s.random_seed}</td>
                  <td className="py-2.5 pr-4 text-xs">
                    {s.is_active_in_memory ? (
                      <span className="text-emerald-600 font-medium">Active</span>
                    ) : (
                      <span className="text-slate-500">Archived</span>
                    )}
                  </td>
                  <td className="py-2.5 pr-4 text-xs text-slate-500">
                    {s.start_time ? new Date(s.start_time).toLocaleString() : "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
