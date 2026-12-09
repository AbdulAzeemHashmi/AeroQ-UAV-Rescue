"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Atom, Play } from "lucide-react";
import { ApiStatusBanner } from "@/components/layout/ApiStatusBanner";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "@/lib/api";

export default function QuantumLabPage() {
  const scenariosQ = useQuery({ queryKey: ["scenarios"], queryFn: api.scenarios });
  const [scenarioId, setScenarioId] = useState("scn-earthquake-01");
  const [reps, setReps] = useState(1);
  const [shots, setShots] = useState(512);
  const [optimizer, setOptimizer] = useState("COBYLA");
  const [useAer, setUseAer] = useState(false);
  const [noiseEnabled, setNoiseEnabled] = useState(false);

  const benchMut = useMutation({
    mutationFn: () =>
      api.quantumBenchmark({
        scenario_id: scenarioId,
        reps,
        shots,
        optimizer_name: optimizer,
        maxiter: 45,
        seed: 42,
        use_aer: useAer || noiseEnabled,
        noise_enabled: noiseEnabled,
        max_qubits: 8,
      }),
  });

  const qaoa = benchMut.data?.qaoa;
  const baselines = benchMut.data?.classical_baselines || [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Quantum Mission Optimization Laboratory</h1>
        <p className="text-sm text-slate-600">
          Execute real Qiskit QAOA circuits on StatevectorSampler or noisy AerSimulator and compare against classical baselines.
        </p>
      </div>

      {/* Controls */}
      <ApiStatusBanner error={scenariosQ.error || benchMut.error} />
      <div className="rounded-xl border border-slate-200 bg-white p-5 grid grid-cols-1 md:grid-cols-6 gap-4 items-end shadow-sm">
        <div className="md:col-span-2">
          <label className="block text-xs text-slate-600 font-medium mb-1">Scenario</label>
          <select
            value={scenarioId}
            onChange={(e) => setScenarioId(e.target.value)}
            className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-sm text-slate-900"
          >
            {(scenariosQ.data || []).length > 0 ? (
              (scenariosQ.data || []).map((s: any) => (
                <option key={s.id} value={s.id}>
                  {s.name}
                </option>
              ))
            ) : (
              <option value="scn-earthquake-01">Shakarparian Parade Ground Earthquake</option>
            )}
          </select>
        </div>

        <div>
          <label className="block text-xs text-slate-600 font-medium mb-1">QAOA Layers (p)</label>
          <input
            type="number"
            min={1}
            max={4}
            value={reps}
            onChange={(e) => setReps(Number(e.target.value))}
            className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-sm text-slate-900"
          />
        </div>

        <div>
          <label className="block text-xs text-slate-600 font-medium mb-1">Shots</label>
          <input
            type="number"
            step={128}
            min={128}
            max={4096}
            value={shots}
            onChange={(e) => setShots(Number(e.target.value))}
            className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-sm text-slate-900"
          />
        </div>

        <div>
          <label className="block text-xs text-slate-600 font-medium mb-1">Optimizer</label>
          <select
            value={optimizer}
            onChange={(e) => setOptimizer(e.target.value)}
            className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-sm text-slate-900"
          >
            <option value="COBYLA">COBYLA</option>
            <option value="SPSA">SPSA</option>
          </select>
        </div>

        <button
          onClick={() => benchMut.mutate()}
          disabled={benchMut.isPending}
          className="inline-flex items-center justify-center gap-2 px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-700 text-white font-semibold text-sm disabled:opacity-50 shadow-sm"
        >
          <Play className="w-4 h-4" />
          {benchMut.isPending ? "Running QAOA..." : "Run QAOA"}
        </button>

        <div className="md:col-span-6 flex flex-wrap gap-6 text-xs text-slate-700 pt-1">
          <label className="inline-flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={useAer}
              onChange={(e) => setUseAer(e.target.checked)}
              className="accent-cyan-600"
            />
            Use Qiskit AerSimulator
          </label>
          <label className="inline-flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={noiseEnabled}
              onChange={(e) => setNoiseEnabled(e.target.checked)}
              className="accent-amber-600"
            />
            Enable NISQ Depolarizing + Readout Noise Model
          </label>
        </div>
      </div>

      {qaoa && (
        <>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs text-slate-500">Qubits</div>
              <div className="text-xl font-bold text-slate-900 mt-1">{qaoa.qubit_count}</div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs text-slate-500">Best Bitstring</div>
              <div className="text-xl font-mono font-bold text-cyan-700 mt-1">{qaoa.best_bitstring}</div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs text-slate-500">Feasibility</div>
              <div className="text-sm font-mono font-bold text-emerald-600 mt-2">
                {qaoa.feasibility_status}
              </div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs text-slate-500">Objective Score</div>
              <div className="text-xl font-bold text-slate-900 mt-1">{qaoa.objective_score}</div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs text-slate-500">Runtime</div>
              <div className="text-xl font-bold text-slate-900 mt-1">{qaoa.execution_time_s}s</div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <h2 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
                <Atom className="w-4 h-4 text-cyan-600" />
                QAOA Measurement Probability Distribution
              </h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={qaoa.measurement_distribution}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="bitstring" stroke="#475569" fontSize={11} />
                    <YAxis stroke="#475569" fontSize={11} />
                    <Tooltip
                      contentStyle={{ backgroundColor: "#ffffff", borderColor: "#cbd5e1", color: "#0f172a" }}
                    />
                    <Bar dataKey="probability" fill="#0891b2" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-5 space-y-3 shadow-sm">
              <h2 className="font-semibold text-slate-900">Quantum vs Classical Benchmark</h2>
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="text-slate-500 border-b border-slate-200">
                    <tr>
                      <th className="py-2">Method</th>
                      <th className="py-2">Feasible</th>
                      <th className="py-2">Covered</th>
                      <th className="py-2">Objective</th>
                      <th className="py-2">Time (s)</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    <tr className="bg-cyan-50/70">
                      <td className="py-2 font-semibold text-cyan-800">QAOA ({qaoa.backend_name})</td>
                      <td className="py-2 text-slate-800">{qaoa.feasibility_status}</td>
                      <td className="py-2 text-slate-800">{qaoa.targets_covered}</td>
                      <td className="py-2 font-mono text-slate-900">{qaoa.objective_score}</td>
                      <td className="py-2 font-mono text-slate-700">{qaoa.execution_time_s}</td>
                    </tr>
                    {baselines.map((b: any) => (
                      <tr key={b.algorithm_name}>
                        <td className="py-2 text-slate-800">{b.algorithm_name}</td>
                        <td className="py-2 text-slate-700">{b.feasible ? "FEASIBLE" : "INFEASIBLE"}</td>
                        <td className="py-2 text-slate-700">{b.targets_covered}</td>
                        <td className="py-2 font-mono text-slate-900">{b.objective_score}</td>
                        <td className="py-2 font-mono text-slate-700">{b.execution_time_s}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <h2 className="font-semibold text-slate-900 mb-4">Decoded QAOA Mission Assignments</h2>
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="text-slate-500 border-b border-slate-200">
                    <tr>
                      <th className="py-2">Drone</th>
                      <th className="py-2">Target</th>
                      <th className="py-2">Distance (m)</th>
                      <th className="py-2">Energy (%)</th>
                      <th className="py-2">Cost</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {(qaoa.assignments || []).map((a: any, idx: number) => (
                      <tr key={idx}>
                        <td className="py-2 font-medium text-slate-900">{a.drone_name}</td>
                        <td className="py-2 text-cyan-700 font-medium">{a.target_name}</td>
                        <td className="py-2 font-mono text-slate-700">{a.distance_m}</td>
                        <td className="py-2 font-mono text-slate-700">{a.energy_pct}%</td>
                        <td className="py-2 font-mono text-slate-900">{a.cost}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <h2 className="font-semibold text-slate-900 mb-4">QAOA Optimizer Convergence Trace</h2>
              <div className="h-52">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart
                    data={(qaoa.convergence_trace || []).map((val: number, idx: number) => ({
                      iter: idx + 1,
                      energy: val,
                    }))}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="iter" stroke="#475569" fontSize={11} />
                    <YAxis stroke="#475569" fontSize={11} />
                    <Tooltip
                      contentStyle={{ backgroundColor: "#ffffff", borderColor: "#cbd5e1", color: "#0f172a" }}
                    />
                    <Line type="monotone" dataKey="energy" stroke="#0891b2" dot={false} strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-5 space-y-2 shadow-sm">
            <h2 className="font-semibold text-slate-900 text-sm">
              QAOA Circuit Diagram (Depth: {qaoa.circuit_info?.depth})
            </h2>
            <pre className="text-[11px] font-mono text-slate-800 bg-slate-50 border border-slate-200 p-4 rounded-lg overflow-x-auto">
              {qaoa.circuit_info?.diagram}
            </pre>
          </div>
        </>
      )}
    </div>
  );
}
