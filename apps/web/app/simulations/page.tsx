"use client";

import dynamic from "next/dynamic";
import { useMutation, useQuery } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { AlertTriangle, Pause, Play, Rocket, RotateCcw, StepForward } from "lucide-react";
import { api } from "@/lib/api";
import { useSimStore } from "@/store/simStore";

const SimulationMap = dynamic(
  () => import("@/components/maps/SimulationMap").then((m) => m.SimulationMap),
  { ssr: false, loading: () => <div className="h-[520px] rounded-xl bg-slate-900 animate-pulse" /> }
);

export default function SimulationsPage() {
  const { activeSimulationId, selectedScenarioId, setActiveSimulationId, setSelectedScenarioId } =
    useSimStore();
  const [simState, setSimState] = useState<any>(null);
  const [autoRunning, setAutoRunning] = useState(false);
  const [method, setMethod] = useState<"qaoa" | "greedy">("qaoa");
  const [speed, setSpeed] = useState(1);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const scenariosQ = useQuery({ queryKey: ["scenarios"], queryFn: api.scenarios });
  const currentScenario = (scenariosQ.data || []).find((s: any) => s.id === selectedScenarioId);

  const createMut = useMutation({
    mutationFn: () =>
      api.createSimulation({
        scenario_id: selectedScenarioId,
        assignment_method: method,
        auto_dispatch: true,
        random_seed: 42,
      }),
    onSuccess: (data) => {
      setErrorMsg(null);
      setActiveSimulationId(data.simulation_id);
      setSimState(data.state);
      setAutoRunning(true);
    },
    onError: (err: any) => setErrorMsg(err?.message || "Failed to deploy swarm."),
  });

  const stepMut = useMutation({
    mutationFn: () => api.stepSimulation(activeSimulationId!, 2.0),
    onSuccess: (data) => {
      setErrorMsg(null);
      setSimState(data.state);
      if (data.simulation_status === "completed") {
        setAutoRunning(false);
      }
    },
    onError: (err: any) => {
      setAutoRunning(false);
      setErrorMsg(err?.message || "Simulation step failed.");
    },
  });

  const resetMut = useMutation({
    mutationFn: () => api.resetSimulation(activeSimulationId!),
    onSuccess: (state) => {
      setAutoRunning(false);
      setSimState(state);
      setErrorMsg(null);
    },
  });

  const speedMut = useMutation({
    mutationFn: (mult: number) => api.updateSimulationSpeed(activeSimulationId!, mult),
    onSuccess: (state) => setSimState(state),
  });

  const faultMut = useMutation({
    mutationFn: (droneId: string) => api.injectFault(activeSimulationId!, droneId, "motor_degradation"),
    onSuccess: (state) => {
      setSimState(state);
    },
  });

  useEffect(() => {
    if (!autoRunning || !activeSimulationId) return;
    const timer = setInterval(() => {
      if (!stepMut.isPending) {
        stepMut.mutate();
      }
    }, 1500);
    return () => clearInterval(timer);
  }, [autoRunning, activeSimulationId]);

  const cfg = currentScenario?.configuration || {};
  const center = cfg.center || { lat: 37.76, lon: -122.42 };
  const targets = simState?.targets || [];
  const rescuedCount = targets.filter((t: any) => t.status === "rescued").length;
  const rescuePct = targets.length > 0 ? Math.round((rescuedCount / targets.length) * 100) : 0;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Live UAV Swarm Simulation</h1>
          <p className="text-sm text-slate-400">
            QAOA mission assignment + A* routing + Hybrid Quantum GRU fault detection &amp; replanning.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select
            value={selectedScenarioId}
            onChange={(e) => setSelectedScenarioId(e.target.value)}
            className="px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-sm text-white"
          >
            {(scenariosQ.data || []).map((s: any) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>

          <select
            value={method}
            onChange={(e) => setMethod(e.target.value as "qaoa" | "greedy")}
            className="px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-sm text-white"
          >
            <option value="qaoa">QAOA Optimizer</option>
            <option value="greedy">Greedy Baseline</option>
          </select>

          <button
            onClick={() => createMut.mutate()}
            disabled={createMut.isPending}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-semibold text-sm disabled:opacity-50"
          >
            <Rocket className="w-4 h-4" />
            {createMut.isPending ? "Optimizing..." : "Deploy Swarm"}
          </button>

          {activeSimulationId && (
            <>
              <button
                onClick={() => setAutoRunning((v) => !v)}
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-slate-700 bg-slate-900 text-sm text-white hover:border-slate-500"
              >
                {autoRunning ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                {autoRunning ? "Pause" : "Resume"}
              </button>
              <button
                onClick={() => stepMut.mutate()}
                disabled={stepMut.isPending}
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-slate-700 bg-slate-900 text-sm text-white hover:border-slate-500"
              >
                <StepForward className="w-4 h-4" />
                Step
              </button>
              <button
                onClick={() => resetMut.mutate()}
                disabled={resetMut.isPending}
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-slate-700 bg-slate-900 text-sm text-white hover:border-slate-500"
              >
                <RotateCcw className="w-4 h-4" />
                Reset
              </button>
              <select
                value={speed}
                onChange={(e) => {
                  const val = Number(e.target.value);
                  setSpeed(val);
                  speedMut.mutate(val);
                }}
                className="px-2.5 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white"
                title="Simulation Speed"
              >
                <option value={1}>1x Speed</option>
                <option value={2}>2x Speed</option>
                <option value={5}>5x Speed</option>
              </select>
            </>
          )}
        </div>
      </div>

      {errorMsg && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-300">
          {errorMsg}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2 space-y-3">
          <SimulationMap
            center={center}
            obstacles={cfg.obstacles || []}
            noFlyZones={cfg.no_fly_zones || []}
            hazardZones={cfg.hazard_zones || []}
            drones={simState?.drones || []}
            targets={targets}
          />
          {/* Map Legend */}
          <div className="flex flex-wrap gap-4 text-xs text-slate-400 px-1">
            <span className="inline-flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-cyan-500 border border-white" /> Drone (In Flight)
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-amber-500 border border-white" /> Drone (Degraded)
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-rose-500" /> Target (Pending)
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" /> Target (Rescued)
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="w-3 h-2 bg-red-500/40 border border-red-500" /> No-Fly Zone
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="w-3 h-2 bg-amber-500/30 border border-amber-500" /> Hazard Zone
            </span>
          </div>
        </div>

        {/* Side Panel: Drones & Events */}
        <div className="space-y-4">
          <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-4 space-y-2.5">
            <div className="flex items-center justify-between text-xs text-slate-400">
              <span>Tick: <strong className="text-white">{simState?.tick ?? 0}</strong></span>
              <span>Replans: <strong className="text-cyan-400">{simState?.replanning_count ?? 0}</strong></span>
              <span>Faults: <strong className="text-amber-400">{simState?.failure_count ?? 0}</strong></span>
            </div>
            <div className="flex items-center justify-between text-xs text-slate-400">
              <span>Status: <strong className="text-emerald-400 uppercase">{simState?.status || "idle"}</strong></span>
              <span>Rescued: <strong className="text-white">{rescuedCount}/{targets.length}</strong></span>
            </div>
            <div className="w-full h-2 rounded-full bg-slate-800 overflow-hidden">
              <div
                className="h-full bg-emerald-500 transition-all duration-300"
                style={{ width: `${rescuePct}%` }}
              />
            </div>
          </div>

          <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-4 space-y-2.5 max-h-[250px] overflow-y-auto">
            <h2 className="text-xs font-mono uppercase tracking-wider text-slate-400">
              Active Fleet &amp; Fault Injection
            </h2>
            {(simState?.drones || []).map((d: any) => (
              <div
                key={d.id}
                className="p-2.5 rounded-lg bg-slate-900/70 border border-slate-800 flex items-center justify-between gap-2 text-xs"
              >
                <div>
                  <div className="font-semibold text-white">{d.drone_name}</div>
                  <div className="text-slate-400">
                    {d.status} • {d.battery_pct}% • {d.motor_temperature}°C
                  </div>
                </div>
                {d.status === "In Flight" && (
                  <button
                    onClick={() => faultMut.mutate(d.id)}
                    className="inline-flex items-center gap-1 px-2 py-1 rounded bg-amber-500/15 hover:bg-amber-500/25 text-amber-300 border border-amber-500/30"
                    title="Simulate motor degradation"
                  >
                    <AlertTriangle className="w-3 h-3" />
                    Fault
                  </button>
                )}
              </div>
            ))}
          </div>

          <div className="rounded-xl border border-slate-800 bg-[#0b1120] p-4 space-y-2 max-h-[200px] overflow-y-auto">
            <h2 className="text-xs font-mono uppercase tracking-wider text-slate-400">
              Mission Event Log
            </h2>
            {(simState?.events || [])
              .slice()
              .reverse()
              .map((ev: any, i: number) => (
                <div key={i} className="text-xs border-l-2 border-cyan-500/40 pl-2 py-0.5">
                  <span className="font-mono text-slate-500">[t={ev.tick}]</span>{" "}
                  <span className="text-slate-300">{ev.description}</span>
                </div>
              ))}
          </div>
        </div>
      </div>
    </div>
  );
}
