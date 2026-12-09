"use client";

import { useQuery } from "@tanstack/react-query";
import { History } from "lucide-react";
import { api } from "@/lib/api";

export default function SimulationHistoryPage() {
  const simsQ = useQuery({ queryKey: ["simulations"], queryFn: api.simulations });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <History className="w-6 h-6 text-cyan-400" />
          Simulation History
        </h1>
        <p className="text-sm text-slate-400">
          Logged simulation runs, scenario bindings, random seeds, and completion status.
        </p>
      </div>

      {simsQ.isError && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-300">
          Failed to load simulation history. Ensure the FastAPI backend is running.
        </div>
      )}

      <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-5 overflow-x-auto">
        {simsQ.isLoading ? (
          <div className="text-sm text-slate-400">Loading simulation runs...</div>
        ) : (simsQ.data || []).length === 0 ? (
          <div className="text-sm text-slate-400">
            No simulation runs recorded yet. Launch a swarm in Live Simulation.
          </div>
        ) : (
          <table className="w-full text-sm text-left">
            <thead className="text-xs uppercase text-slate-400 border-b border-slate-800">
              <tr>
                <th className="py-2.5 pr-4">Run Name</th>
                <th className="py-2.5 pr-4">Scenario ID</th>
                <th className="py-2.5 pr-4">Status</th>
                <th className="py-2.5 pr-4">Seed</th>
                <th className="py-2.5 pr-4">In-Memory</th>
                <th className="py-2.5 pr-4">Started (UTC)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {(simsQ.data || []).map((s: any) => (
                <tr key={s.id} className="hover:bg-slate-900/40">
                  <td className="py-2.5 pr-4 font-medium text-white">{s.simulation_name}</td>
                  <td className="py-2.5 pr-4 font-mono text-xs text-cyan-300">{s.scenario_id}</td>
                  <td className="py-2.5 pr-4">
                    <span className="px-2 py-0.5 rounded bg-slate-800 text-xs text-slate-200">
                      {s.simulation_status}
                    </span>
                  </td>
                  <td className="py-2.5 pr-4 font-mono text-xs">{s.random_seed}</td>
                  <td className="py-2.5 pr-4 text-xs">
                    {s.is_active_in_memory ? (
                      <span className="text-emerald-400">Active</span>
                    ) : (
                      <span className="text-slate-500">Archived</span>
                    )}
                  </td>
                  <td className="py-2.5 pr-4 text-xs text-slate-400">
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
