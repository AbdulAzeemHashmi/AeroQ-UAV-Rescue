"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { BrainCircuit, RefreshCw } from "lucide-react";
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
          <h1 className="text-2xl font-bold text-white">AI &amp; Hybrid Quantum Health Laboratory</h1>
          <p className="text-sm text-slate-400">
            PyTorch GRU vs. Hybrid Quantum GRU (4-qubit PennyLane VQC) trained on synthetic UAV telemetry sequences.
          </p>
        </div>
        <button
          onClick={() => trainMut.mutate()}
          disabled={trainMut.isPending}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-semibold text-sm disabled:opacity-50"
        >
          <RefreshCw className={`w-4 h-4 ${trainMut.isPending ? "animate-spin" : ""}`} />
          {trainMut.isPending ? "Training Models..." : "Retrain Both Models"}
        </button>
      </div>

      {m?.ready && (
        <>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {[c, h].map((model: any) => (
              <div key={model.model_name} className="rounded-xl border border-slate-800 bg-[#0b1120] p-5 space-y-3">
                <div className="flex items-center justify-between">
                  <h2 className="font-semibold text-white flex items-center gap-2">
                    <BrainCircuit className="w-4 h-4 text-cyan-400" />
                    {model.model_name}
                  </h2>
                  <span className="text-xs font-mono text-slate-400">{model.param_count} params</span>
                </div>
                <div className="text-xs font-mono text-slate-400">{model.architecture}</div>
                <div className="grid grid-cols-4 gap-2 pt-2 text-center">
                  <div className="rounded-lg bg-slate-900 p-2.5">
                    <div className="text-[11px] text-slate-400">Accuracy</div>
                    <div className="text-base font-bold text-white">{(model.accuracy * 100).toFixed(1)}%</div>
                  </div>
                  <div className="rounded-lg bg-slate-900 p-2.5">
                    <div className="text-[11px] text-slate-400">Macro F1</div>
                    <div className="text-base font-bold text-cyan-300">{model.f1_macro}</div>
                  </div>
                  <div className="rounded-lg bg-slate-900 p-2.5">
                    <div className="text-[11px] text-slate-400">Train Time</div>
                    <div className="text-base font-bold text-white">{model.training_time_s}s</div>
                  </div>
                  <div className="rounded-lg bg-slate-900 p-2.5">
                    <div className="text-[11px] text-slate-400">Infer/Sample</div>
                    <div className="text-base font-bold text-white">{model.inference_ms_per_sample}ms</div>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Interactive Inference Tester */}
          <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-5 space-y-4">
            <h2 className="font-semibold text-white">Live Hybrid Quantum GRU Inference Test</h2>
            <div className="flex flex-wrap items-center gap-3">
              <select
                value={testRegime}
                onChange={(e) => setTestRegime(e.target.value as any)}
                className="px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-sm text-white"
              >
                <option value="normal">Simulated Nominal Flight Telemetry</option>
                <option value="degraded">Simulated Motor Bearing Degradation</option>
                <option value="critical">Simulated Critical Thermal/RF Failure</option>
              </select>
              <button
                onClick={() => predictMut.mutate()}
                disabled={predictMut.isPending}
                className="px-4 py-2 rounded-lg bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-sm"
              >
                Run Hybrid QGRU Inference
              </button>
            </div>
            {predictMut.data && (
              <div className="p-4 rounded-lg bg-slate-900 border border-slate-800 text-sm flex flex-wrap gap-6 items-center">
                <div>
                  Prediction: <strong className="text-cyan-300">{predictMut.data.prediction}</strong>
                </div>
                <div>
                  Confidence: <strong className="text-white">{(predictMut.data.confidence * 100).toFixed(1)}%</strong>
                </div>
                <div className="text-xs font-mono text-slate-400">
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
