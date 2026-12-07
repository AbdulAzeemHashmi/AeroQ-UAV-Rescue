"use client";

import { useQuery } from "@tanstack/react-query";
import { Download } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "@/lib/api";

export default function AnalyticsPage() {
  const overviewQ = useQuery({ queryKey: ["overview"], queryFn: api.analyticsOverview });
  const quantumQ = useQuery({ queryKey: ["quantum-results"], queryFn: api.quantumResults });
  const aiQ = useQuery({ queryKey: ["ai-metrics"], queryFn: api.aiMetrics });

  const exportJson = () => {
    const payload = {
      overview: overviewQ.data,
      quantum_results: quantumQ.data,
      ai_metrics: aiQ.data,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "aeroq-analytics.json";
    a.click();
  };

  const exportCsv = () => {
    const rows = (quantumQ.data || []).map(
      (r: any) =>
        `${r.id},${r.algorithm_name},${r.qubit_count},${r.objective_score},${r.feasibility_status},${r.execution_time}`
    );
    const csv = ["id,algorithm,qubits,objective_score,feasibility,execution_time_s", ...rows].join("\n");
    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "aeroq-quantum-runs.csv";
    a.click();
  };

  const aiChartData = aiQ.data?.ready
    ? [
        {
          metric: "Accuracy",
          Classical: aiQ.data.classical_gru.accuracy,
          HybridQuantum: aiQ.data.hybrid_quantum_gru.accuracy,
        },
        {
          metric: "Macro F1",
          Classical: aiQ.data.classical_gru.f1_macro,
          HybridQuantum: aiQ.data.hybrid_quantum_gru.f1_macro,
        },
      ]
    : [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Performance Analytics &amp; Benchmarking</h1>
          <p className="text-sm text-slate-400">
            Simulation outcomes, quantum optimization logs, and AI model comparisons.
          </p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={exportCsv}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-slate-700 bg-slate-900 text-xs text-white hover:border-slate-500"
          >
            <Download className="w-3.5 h-3.5" />
            Export CSV
          </button>
          <button
            onClick={exportJson}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-cyan-500 text-slate-950 font-semibold text-xs hover:bg-cyan-400"
          >
            <Download className="w-3.5 h-3.5" />
            Export JSON
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-5">
          <h2 className="font-semibold text-white mb-4">AI Model Comparison (Synthetic Test Set)</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={aiChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="metric" stroke="#94a3b8" fontSize={12} />
                <YAxis domain={[0, 1]} stroke="#94a3b8" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#1e293b" }} />
                <Bar dataKey="Classical" fill="#64748b" radius={[4, 4, 0, 0]} />
                <Bar dataKey="HybridQuantum" fill="#06b6d4" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-5 space-y-3">
          <h2 className="font-semibold text-white">Recent Quantum Optimization Runs</h2>
          <div className="overflow-x-auto max-h-64 overflow-y-auto">
            <table className="w-full text-xs text-left">
              <thead className="text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="py-2">Algorithm</th>
                  <th className="py-2">Qubits</th>
                  <th className="py-2">Score</th>
                  <th className="py-2">Feasibility</th>
                  <th className="py-2">Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {(quantumQ.data || []).map((r: any) => (
                  <tr key={r.id}>
                    <td className="py-2 font-mono text-cyan-300">{r.algorithm_name}</td>
                    <td className="py-2">{r.qubit_count}</td>
                    <td className="py-2 font-mono">{r.objective_score}</td>
                    <td className="py-2">{r.feasibility_status}</td>
                    <td className="py-2 font-mono">{r.execution_time}s</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
