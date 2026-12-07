"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { Activity, Atom, Battery, BrainCircuit, Plane, Target } from "lucide-react";
import { api } from "@/lib/api";

export default function DashboardPage() {
  const healthQ = useQuery({ queryKey: ["health"], queryFn: api.health });
  const overviewQ = useQuery({ queryKey: ["overview"], queryFn: api.analyticsOverview });
  const scenariosQ = useQuery({ queryKey: ["scenarios"], queryFn: api.scenarios });

  const counts = overviewQ.data?.counts || {};
  const fleet = overviewQ.data?.fleet || {};
  const latestQ = overviewQ.data?.latest_quantum;
  const mlSummary = overviewQ.data?.ml_summary;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Disaster Command Center</h1>
          <p className="text-sm text-slate-400">
            Real-time overview of swarm readiness, quantum mission optimization, and AI health telemetry.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Link
            href="/simulations"
            className="px-4 py-2 rounded-lg bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-semibold text-sm"
          >
            Launch Simulation
          </Link>
        </div>
      </div>

      {/* System Status Banner */}
      <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-4 flex flex-wrap gap-4 items-center justify-between text-xs">
        <div className="flex flex-wrap gap-4">
          <span>
            API:{" "}
            <strong className={healthQ.data ? "text-emerald-400" : "text-rose-400"}>
              {healthQ.isLoading ? "checking..." : healthQ.data?.status || "offline"}
            </strong>
          </span>
          <span>
            Database:{" "}
            <strong className="text-slate-200">{healthQ.data?.database || "—"}</strong>
          </span>
          <span>
            Quantum Engine:{" "}
            <strong className="text-cyan-400">{healthQ.data?.quantum_module || "—"}</strong>
          </span>
          <span>
            AI Models:{" "}
            <strong className="text-emerald-400">{healthQ.data?.ai_models || "—"}</strong>
          </span>
        </div>
        <span className="text-slate-500">Simulated research environment</span>
      </div>

      {/* KPI Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-4">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Available Drones</span>
            <Plane className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="mt-2 text-2xl font-bold text-white">{counts.drones ?? "—"}</div>
          <div className="mt-1 text-xs text-slate-400">
            Across {counts.scenarios ?? 0} scenarios
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-4">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Rescue Targets</span>
            <Target className="w-4 h-4 text-amber-400" />
          </div>
          <div className="mt-2 text-2xl font-bold text-white">{counts.total_targets ?? "—"}</div>
          <div className="mt-1 text-xs text-slate-400">
            Active sims: {counts.active_simulations ?? 0}
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-4">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Avg Fleet Battery</span>
            <Battery className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="mt-2 text-2xl font-bold text-white">
            {fleet.average_battery_pct != null ? `${fleet.average_battery_pct}%` : "—"}
          </div>
          <div className="mt-1 text-xs text-slate-400">
            Health score: {fleet.average_health_score ?? "—"}
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-4">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>AI Anomaly Alerts</span>
            <Activity className="w-4 h-4 text-rose-400" />
          </div>
          <div className="mt-2 text-2xl font-bold text-white">{counts.ai_alerts ?? 0}</div>
          <div className="mt-1 text-xs text-slate-400">
            Quantum runs: {counts.quantum_runs ?? 0}
          </div>
        </div>
      </div>

      {/* Quantum & AI Summaries */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold text-white flex items-center gap-2">
              <Atom className="w-4 h-4 text-cyan-400" />
              Latest Quantum Optimization
            </h2>
            <Link href="/quantum-lab" className="text-xs text-cyan-400 hover:underline">
              Open Quantum Lab →
            </Link>
          </div>
          {latestQ ? (
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div>
                <div className="text-xs text-slate-400">Algorithm</div>
                <div className="font-mono text-slate-100">{latestQ.algorithm}</div>
              </div>
              <div>
                <div className="text-xs text-slate-400">Qubits</div>
                <div className="font-mono text-slate-100">{latestQ.qubit_count}</div>
              </div>
              <div>
                <div className="text-xs text-slate-400">Objective Score</div>
                <div className="font-mono text-emerald-400">{latestQ.objective_score}</div>
              </div>
              <div>
                <div className="text-xs text-slate-400">Feasibility</div>
                <div className="font-mono text-cyan-300">{latestQ.feasibility_status}</div>
              </div>
            </div>
          ) : (
            <p className="text-sm text-slate-400">
              No QAOA runs logged yet. Visit Quantum Lab or start a simulation.
            </p>
          )}
        </div>

        <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold text-white flex items-center gap-2">
              <BrainCircuit className="w-4 h-4 text-emerald-400" />
              AI Health Models Summary
            </h2>
            <Link href="/ai-lab" className="text-xs text-cyan-400 hover:underline">
              Open AI Lab →
            </Link>
          </div>
          {mlSummary ? (
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div>
                <div className="text-xs text-slate-400">Classical GRU Macro F1</div>
                <div className="font-mono text-slate-100">{mlSummary.classical_f1}</div>
              </div>
              <div>
                <div className="text-xs text-slate-400">Hybrid QGRU Macro F1</div>
                <div className="font-mono text-cyan-300">{mlSummary.hybrid_f1}</div>
              </div>
            </div>
          ) : (
            <p className="text-sm text-slate-400">
              Models not yet trained. Open AI Lab to run training or check metrics.
            </p>
          )}
        </div>
      </div>

      {/* Scenarios Table */}
      <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-5">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-semibold text-white">Configured Disaster Scenarios</h2>
          <Link href="/scenarios" className="text-xs text-cyan-400 hover:underline">
            Manage Scenarios →
          </Link>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs uppercase text-slate-400 border-b border-slate-800">
              <tr>
                <th className="py-2 pr-4">Scenario</th>
                <th className="py-2 pr-4">Type</th>
                <th className="py-2 pr-4">Location</th>
                <th className="py-2 pr-4">Drones</th>
                <th className="py-2 pr-4">Targets</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {(scenariosQ.data || []).map((s: any) => (
                <tr key={s.id} className="hover:bg-slate-900/40">
                  <td className="py-2.5 pr-4 font-medium text-slate-100">{s.name}</td>
                  <td className="py-2.5 pr-4 font-mono text-xs text-cyan-300">{s.disaster_type}</td>
                  <td className="py-2.5 pr-4 text-slate-400">{s.location_name}</td>
                  <td className="py-2.5 pr-4">{s.drones?.length ?? 0}</td>
                  <td className="py-2.5 pr-4">{s.rescue_targets?.length ?? 0}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
