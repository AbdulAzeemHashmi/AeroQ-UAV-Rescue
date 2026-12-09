"use client";

import dynamic from "next/dynamic";
import { useMutation, useQuery } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { AlertTriangle, Pause, Play, Rocket, RotateCcw, StepForward } from "lucide-react";
import { ApiStatusBanner } from "@/components/layout/ApiStatusBanner";
import { api } from "@/lib/api";
import { useSimStore } from "@/store/simStore";

const SimulationMap = dynamic(
  () => import("@/components/maps/SimulationMap").then((m) => m.SimulationMap),
  { ssr: false, loading: () => <div className="h-[520px] rounded-xl bg-slate-100 animate-pulse" /> }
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
  const center = cfg.center || { lat: 33.686, lon: 73.0715 };

  // Show scenario's initial drones & targets on the map even before Deploy Swarm is clicked
  const mapDrones =
    simState?.drones ||
    (currentScenario?.drones || []).map((d: any) => ({
      id: d.id,
      drone_name: d.drone_name,
      lat: d.current_position?.lat ?? center.lat,
      lon: d.current_position?.lon ?? center.lon,
      battery_pct: d.current_battery,
      health_score: d.health_score,
      status: d.operational_status || "Available",
      motor_temperature: 44,
      vibration: 0.14,
      route: [],
    }));

  const targets =
    simState?.targets ||
    (currentScenario?.rescue_targets || []).map((t: any) => ({
      id: t.id,
      name: t.name,
      lat: t.latitude,
      lon: t.longitude,
      priority: t.priority,
      thermal_required: Boolean(t.sensor_requirements?.thermal),
      status: t.status || "pending",
    }));

  const rescuedCount = targets.filter((t: any) => t.status === "rescued").length;
  const rescuePct = targets.length > 0 ? Math.round((rescuedCount / targets.length) * 100) : 0;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Live UAV Swarm Simulation</h1>
          <p className="text-sm text-slate-600">
            QAOA mission assignment + A* routing + Hybrid Quantum GRU fault detection &amp; replanning.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select
            value={selectedScenarioId}
            onChange={(e) => setSelectedScenarioId(e.target.value)}
            aria-label="Select Disaster Scenario"
            className="px-3 py-2 rounded-lg bg-white border border-slate-300 text-sm text-slate-900 shadow-sm min-w-[220px]"
          >
            {(scenariosQ.data || []).length > 0 ? (
              (scenariosQ.data || []).map((s: any) => (
                <option key={s.id} value={s.id}>
                  {s.name}
                </option>
              ))
            ) : (
              <option value="scn-earthquake-01">
                {scenariosQ.isLoading ? "Loading scenarios..." : "Shakarparian Parade Ground Earthquake"}
              </option>
            )}
          </select>

          <select
            value={method}
            onChange={(e) => setMethod(e.target.value as "qaoa" | "greedy")}
            className="px-3 py-2 rounded-lg bg-white border border-slate-300 text-sm text-slate-900 shadow-sm"
          >
            <option value="qaoa">QAOA Optimizer</option>
            <option value="greedy">Greedy Baseline</option>
          </select>

          <button
            onClick={() => createMut.mutate()}
            disabled={createMut.isPending}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-700 text-white font-semibold text-sm disabled:opacity-50 shadow-sm"
          >
            <Rocket className="w-4 h-4" />
            {createMut.isPending ? "Optimizing..." : "Deploy Swarm"}
          </button>

          {activeSimulationId && (
            <>
              <button
                onClick={() => setAutoRunning((v) => !v)}
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-slate-300 bg-white text-sm text-slate-800 hover:bg-slate-50 shadow-sm"
              >
                {autoRunning ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                {autoRunning ? "Pause" : "Resume"}
              </button>
              <button
                onClick={() => stepMut.mutate()}
                disabled={stepMut.isPending}
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-slate-300 bg-white text-sm text-slate-800 hover:bg-slate-50 shadow-sm"
              >
                <StepForward className="w-4 h-4" />
                Step
              </button>
              <button
                onClick={() => resetMut.mutate()}
                disabled={resetMut.isPending}
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-slate-300 bg-white text-sm text-slate-800 hover:bg-slate-50 shadow-sm"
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
                className="px-2.5 py-2 rounded-lg bg-white border border-slate-300 text-xs text-slate-800 shadow-sm"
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

      <ApiStatusBanner error={scenariosQ.error} />
      {errorMsg && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700">
          {errorMsg}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2 rounded-xl border border-slate-200 bg-white p-4 space-y-3 shadow-sm">
          <SimulationMap
            center={center}
            obstacles={cfg.obstacles || []}
            noFlyZones={cfg.no_fly_zones || []}
            hazardZones={cfg.hazard_zones || []}
            drones={mapDrones}
            targets={targets}
          />
          <div className="flex flex-wrap gap-4 text-xs text-slate-600 px-1">
            <span className="inline-flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-cyan-500 border border-slate-400" /> Drone (In Flight)
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-amber-500 border border-slate-400" /> Drone (Degraded)
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-rose-500" /> Target (Pending)
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" /> Target (Rescued)
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="w-3 h-2 bg-red-500/30 border border-red-500" /> No-Fly Zone
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="w-3 h-2 bg-amber-500/30 border border-amber-500" /> Hazard Zone
            </span>
          </div>
        </div>

        {/* Side Panel: Drones & Events */}
        <div className="space-y-4">
          <div className="rounded-xl border border-slate-200 bg-white p-4 space-y-2.5 shadow-sm">
            <div className="flex items-center justify-between text-xs text-slate-600">
              <span>Tick: <strong className="text-slate-900">{simState?.tick ?? 0}</strong></span>
              <span>Replans: <strong className="text-cyan-700">{simState?.replanning_count ?? 0}</strong></span>
              <span>Faults: <strong className="text-amber-600">{simState?.failure_count ?? 0}</strong></span>
            </div>
            <div className="flex items-center justify-between text-xs text-slate-600">
              <span>Status: <strong className="text-emerald-600 uppercase">{simState?.status || "idle"}</strong></span>
              <span>Rescued: <strong className="text-slate-900">{rescuedCount}/{targets.length}</strong></span>
            </div>
            <div className="w-full h-2 rounded-full bg-slate-200 overflow-hidden">
              <div
                className="h-full bg-emerald-500 transition-all duration-300"
                style={{ width: `${rescuePct}%` }}
              />
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-4 space-y-2.5 max-h-[250px] overflow-y-auto shadow-sm">
            <h2 className="text-xs font-mono uppercase tracking-wider text-slate-500">
              Active Fleet &amp; Fault Injection
            </h2>
            {(simState?.drones || []).map((d: any) => (
              <div
                key={d.id}
                className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 flex items-center justify-between gap-2 text-xs"
              >
                <div>
                  <div className="font-semibold text-slate-900">{d.drone_name}</div>
                  <div className="text-slate-600">
                    {d.status} • {d.battery_pct}% • {d.motor_temperature}°C
                  </div>
                </div>
                {d.status === "In Flight" && (
                  <button
                    onClick={() => faultMut.mutate(d.id)}
                    className="inline-flex items-center gap-1 px-2 py-1 rounded bg-amber-50 hover:bg-amber-100 text-amber-800 border border-amber-300 font-medium"
                    title="Simulate motor degradation"
                  >
                    <AlertTriangle className="w-3 h-3" />
                    Fault
                  </button>
                )}
              </div>
            ))}
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-4 space-y-2 max-h-[200px] overflow-y-auto shadow-sm">
            <h2 className="text-xs font-mono uppercase tracking-wider text-slate-500">
              Mission Event Log
            </h2>
            {(simState?.events || [])
              .slice()
              .reverse()
              .map((ev: any, i: number) => (
                <div key={i} className="text-xs border-l-2 border-cyan-600/50 pl-2 py-0.5">
                  <span className="font-mono text-slate-500">[t={ev.tick}]</span>{" "}
                  <span className="text-slate-700">{ev.description}</span>
                </div>
              ))}
          </div>
        </div>
      </div>
    </div>
  );
}
