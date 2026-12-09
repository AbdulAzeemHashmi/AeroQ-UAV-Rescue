"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { BrainCircuit, RefreshCw } from "lucide-react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "@/lib/api";

export default function AILabPage() {
  const qc = useQueryClient();
  const metricsQ = useQuery({ queryKey: ["ai-metrics"], queryFn: api.aiMetrics });
  const [testRegime, setTestRegime] = useState<"normal" | "degraded" | "critical">("degraded");

  const trainMut = useMutation({
    mutationFn: () => api.aiTrain({ num_episodes: 180, epochs: 12, seed: 42 }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["ai-metrics"] }),
  });

  const predictMut = useMutation({
    mutationFn: () => {
      const base =
        testRegime === "normal"
          ? { battery_percentage: 88, battery_voltage: 22.6, motor_temperature: 47, vibration: 0.18, gps_drift: 0.4, signal_strength: -57, motor_current: 15 }
          : testRegime === "degraded"
          ? { battery_percentage: 68, battery_voltage: 21.7, motor_temperature: 71, vibration: 0.78, gps_drift: 1.3, signal_strength: -69, motor_current: 23 }
          : { battery_percentage: 42, battery_voltage: 20.5, motor_temperature: 89, vibration: 1.35, gps_drift: 4.1, signal_strength: -84, motor_current: 30 };
      const seq = Array.from({ length: 20 }, () => base);
      return api.aiPredict({ model_type: "hybrid_quantum_gru", telemetry_sequence: seq });
    },
  });

  const m = metricsQ.data;
  const c = m?.classical_gru;
  const h = m?.hybrid_quantum_gru;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">AI &amp; Hybrid Quantum Health Laboratory</h1>
          <p className="text-sm text-slate-600">
            PyTorch GRU vs. Hybrid Quantum GRU (4-qubit PennyLane VQC) trained on synthetic UAV telemetry sequences.
          </p>
        </div>
        <button
          onClick={() => trainMut.mutate()}
          disabled={trainMut.isPending}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-700 text-white font-semibold text-sm disabled:opacity-50 shadow-sm"
        >
          <RefreshCw className={`w-4 h-4 ${trainMut.isPending ? "animate-spin" : ""}`} />
          {trainMut.isPending ? "Training Models..." : "Retrain Both Models"}
        </button>
      </div>

      {m?.ready && (
        <>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {[c, h].map((model: any) => (
              <div key={model.model_name} className="rounded-xl border border-slate-200 bg-white p-5 space-y-3 shadow-sm">
                <div className="flex items-center justify-between">
                  <h2 className="font-semibold text-slate-900 flex items-center gap-2">
                    <BrainCircuit className="w-4 h-4 text-cyan-600" />
                    {model.model_name}
                  </h2>
                  <span className="text-xs font-mono text-slate-500">{model.param_count} params</span>
                </div>
                <div className="text-xs font-mono text-slate-500">{model.architecture}</div>
                <div className="grid grid-cols-4 gap-2 pt-2 text-center">
                  <div className="rounded-lg bg-slate-50 border border-slate-200 p-2.5">
                    <div className="text-[11px] text-slate-500">Accuracy</div>
                    <div className="text-base font-bold text-slate-900">{(model.accuracy * 100).toFixed(1)}%</div>
                  </div>
                  <div className="rounded-lg bg-slate-50 border border-slate-200 p-2.5">
                    <div className="text-[11px] text-slate-500">Macro F1</div>
                    <div className="text-base font-bold text-cyan-700">{model.f1_macro}</div>
                  </div>
                  <div className="rounded-lg bg-slate-50 border border-slate-200 p-2.5">
                    <div className="text-[11px] text-slate-500">Train Time</div>
                    <div className="text-base font-bold text-slate-900">{model.training_time_s}s</div>
                  </div>
                  <div className="rounded-lg bg-slate-50 border border-slate-200 p-2.5">
                    <div className="text-[11px] text-slate-500">Infer/Sample</div>
                    <div className="text-base font-bold text-slate-900">{model.inference_ms_per_sample}ms</div>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Training Curves & Confusion Matrices */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <h2 className="font-semibold text-slate-900 mb-4">Validation Loss Convergence</h2>
              <div className="h-60">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart
                    data={(c.history || []).map((row: any, idx: number) => ({
                      epoch: row.epoch,
                      Classical: row.val_loss,
                      HybridQuantum: h.history?.[idx]?.val_loss,
                    }))}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="epoch" stroke="#475569" fontSize={11} />
                    <YAxis stroke="#475569" fontSize={11} />
                    <Tooltip
                      contentStyle={{ backgroundColor: "#ffffff", borderColor: "#cbd5e1", color: "#0f172a" }}
                    />
                    <Legend />
                    <Line type="monotone" dataKey="Classical" stroke="#64748b" strokeWidth={2} />
                    <Line type="monotone" dataKey="HybridQuantum" stroke="#0891b2" strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-5 space-y-4 shadow-sm">
              <h2 className="font-semibold text-slate-900">Test Confusion Matrix (Hybrid QGRU)</h2>
              <table className="w-full text-xs text-center border border-slate-200">
                <thead className="bg-slate-50 text-slate-600">
                  <tr>
                    <th className="p-2 text-left">True \ Pred</th>
                    <th className="p-2">Normal</th>
                    <th className="p-2">Degraded</th>
                    <th className="p-2">Critical</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {["Normal", "Degraded", "Critical"].map((label, rIdx) => (
                    <tr key={label}>
                      <td className="p-2 text-left font-medium text-slate-900">{label}</td>
                      {(h.confusion_matrix?.[rIdx] || [0, 0, 0]).map((val: number, cIdx: number) => (
                        <td
                          key={cIdx}
                          className={`p-2 font-mono ${
                            rIdx === cIdx ? "text-emerald-600 font-bold" : "text-slate-500"
                          }`}
                        >
                          {val}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="text-[11px] text-slate-500">
                Evaluated on {h.test_samples} held-out synthetic telemetry sequences (strict episode split).
              </p>
            </div>
          </div>

          {/* Interactive Inference Tester */}
          <div className="rounded-xl border border-slate-200 bg-white p-5 space-y-4 shadow-sm">
            <h2 className="font-semibold text-slate-900">Live Hybrid Quantum GRU Inference Test</h2>
            <div className="flex flex-wrap items-center gap-3">
              <select
                value={testRegime}
                onChange={(e) => setTestRegime(e.target.value as any)}
                className="px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-sm text-slate-900"
              >
                <option value="normal">Simulated Nominal Flight Telemetry</option>
                <option value="degraded">Simulated Motor Bearing Degradation</option>
                <option value="critical">Simulated Critical Thermal/RF Failure</option>
              </select>
              <button
                onClick={() => predictMut.mutate()}
                disabled={predictMut.isPending}
                className="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm shadow-sm"
              >
                Run Hybrid QGRU Inference
              </button>
            </div>
            {predictMut.data && (
              <div className="p-4 rounded-lg bg-slate-50 border border-slate-200 text-sm flex flex-wrap gap-6 items-center">
                <div>
                  Prediction: <strong className="text-cyan-700">{predictMut.data.prediction}</strong>
                </div>
                <div>
                  Confidence: <strong className="text-slate-900">{(predictMut.data.confidence * 100).toFixed(1)}%</strong>
                </div>
                <div className="text-xs font-mono text-slate-600">
                  Probs: {JSON.stringify(predictMut.data.probabilities)}
                </div>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
