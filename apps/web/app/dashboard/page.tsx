"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { Activity, Atom, Battery, BrainCircuit, Plane, Target } from "lucide-react";
import { ApiStatusBanner } from "@/components/layout/ApiStatusBanner";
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
          <h1 className="text-2xl font-bold text-slate-900">Disaster Command Center</h1>
          <p className="text-sm text-slate-600">
            Real-time overview of swarm readiness, quantum mission optimization, and AI health telemetry.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Link
            href="/simulations"
            className="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-700 text-white font-semibold text-sm shadow-sm"
          >
            Launch Simulation
          </Link>
        </div>
      </div>

      {/* System Status Banner */}
      <ApiStatusBanner error={healthQ.error || overviewQ.error} />
      <div className="rounded-xl border border-slate-200 bg-white p-4 flex flex-wrap gap-4 items-center justify-between text-xs shadow-sm">
        <div className="flex flex-wrap gap-5">
          <span className="text-slate-600">
            API:{" "}
            <strong className={healthQ.data ? "text-emerald-600" : "text-rose-600"}>
              {healthQ.isLoading ? "checking..." : healthQ.data?.status || "offline"}
            </strong>
          </span>
          <span className="text-slate-600">
            Database:{" "}
            <strong className="text-slate-900">{healthQ.data?.database || "—"}</strong>
          </span>
          <span className="text-slate-600">
            Supabase:{" "}
            <strong className="text-cyan-700">{healthQ.data?.supabase || "—"}</strong>
          </span>
          <span className="text-slate-600">
            Quantum Engine:{" "}
            <strong className="text-cyan-700">{healthQ.data?.quantum_module || "—"}</strong>
          </span>
          <span className="text-slate-600">
            AI Models:{" "}
            <strong className="text-emerald-600">{healthQ.data?.ai_models || "—"}</strong>
          </span>
        </div>
        <span className="text-slate-500">Simulated research environment</span>
      </div>

      {/* KPI Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 text-xs font-medium">
            <span>Available Drones</span>
            <Plane className="w-4 h-4 text-cyan-600" />
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">{counts.drones ?? "—"}</div>
          <div className="mt-1 text-xs text-slate-500">
            Across {counts.scenarios ?? 0} scenarios
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 text-xs font-medium">
            <span>Rescue Targets</span>
            <Target className="w-4 h-4 text-amber-600" />
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">{counts.total_targets ?? "—"}</div>
          <div className="mt-1 text-xs text-slate-500">
            Active sims: {counts.active_simulations ?? 0}
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 text-xs font-medium">
            <span>Avg Fleet Battery</span>
            <Battery className="w-4 h-4 text-emerald-600" />
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">
            {fleet.average_battery_pct != null ? `${fleet.average_battery_pct}%` : "—"}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            Health score: {fleet.average_health_score ?? "—"}
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 text-xs font-medium">
            <span>AI Anomaly Alerts</span>
            <Activity className="w-4 h-4 text-rose-600" />
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">{counts.ai_alerts ?? 0}</div>
          <div className="mt-1 text-xs text-slate-500">
            Quantum runs: {counts.quantum_runs ?? 0}
          </div>
        </div>
      </div>

      {/* Quantum & AI Summaries */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="rounded-xl border border-slate-200 bg-white p-5 space-y-3 shadow-sm">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold text-slate-900 flex items-center gap-2">
              <Atom className="w-4 h-4 text-cyan-600" />
              Latest Quantum Optimization
            </h2>
            <Link href="/quantum-lab" className="text-xs font-medium text-cyan-700 hover:underline">
              Open Quantum Lab →
            </Link>
          </div>
          {latestQ ? (
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div>
                <div className="text-xs text-slate-500">Algorithm</div>
                <div className="font-mono text-slate-900">{latestQ.algorithm}</div>
              </div>
              <div>
                <div className="text-xs text-slate-500">Qubits</div>
                <div className="font-mono text-slate-900">{latestQ.qubit_count}</div>
              </div>
              <div>
                <div className="text-xs text-slate-500">Objective Score</div>
                <div className="font-mono text-emerald-600 font-semibold">{latestQ.objective_score}</div>
              </div>
              <div>
                <div className="text-xs text-slate-500">Feasibility</div>
                <div className="font-mono text-cyan-700 font-semibold">{latestQ.feasibility_status}</div>
              </div>
            </div>
          ) : (
            <p className="text-sm text-slate-500">
              No QAOA runs logged yet. Visit Quantum Lab or start a simulation.
            </p>
          )}
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 space-y-3 shadow-sm">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold text-slate-900 flex items-center gap-2">
              <BrainCircuit className="w-4 h-4 text-emerald-600" />
              AI Health Models Summary
            </h2>
            <Link href="/ai-lab" className="text-xs font-medium text-cyan-700 hover:underline">
              Open AI Lab →
            </Link>
          </div>
          {mlSummary ? (
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div>
                <div className="text-xs text-slate-500">Classical GRU Macro F1</div>
                <div className="font-mono text-slate-900 font-semibold">{mlSummary.classical_f1}</div>
              </div>
              <div>
                <div className="text-xs text-slate-500">Hybrid QGRU Macro F1</div>
                <div className="font-mono text-cyan-700 font-semibold">{mlSummary.hybrid_f1}</div>
              </div>
            </div>
          ) : (
            <p className="text-sm text-slate-500">
              Models not yet trained. Open AI Lab to run training or check metrics.
            </p>
          )}
        </div>
      </div>

      {/* Scenarios Table */}
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-semibold text-slate-900">Configured Disaster Scenarios</h2>
          <Link href="/scenarios" className="text-xs font-medium text-cyan-700 hover:underline">
            Manage Scenarios →
          </Link>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs uppercase text-slate-500 border-b border-slate-200">
              <tr>
                <th className="py-2 pr-4">Scenario</th>
                <th className="py-2 pr-4">Type</th>
                <th className="py-2 pr-4">Location</th>
                <th className="py-2 pr-4">Drones</th>
                <th className="py-2 pr-4">Targets</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {(scenariosQ.data || []).map((s: any) => (
                <tr key={s.id} className="hover:bg-slate-50">
                  <td className="py-2.5 pr-4 font-medium text-slate-900">{s.name}</td>
                  <td className="py-2.5 pr-4 font-mono text-xs text-cyan-700">{s.disaster_type}</td>
                  <td className="py-2.5 pr-4 text-slate-600">{s.location_name}</td>
                  <td className="py-2.5 pr-4 text-slate-700">{s.drones?.length ?? 0}</td>
                  <td className="py-2.5 pr-4 text-slate-700">{s.rescue_targets?.length ?? 0}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
