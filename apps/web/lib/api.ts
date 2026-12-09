/** Typed HTTP client for AeroQ FastAPI backend. */

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API ${res.status}: ${text || res.statusText}`);
  }
  if (res.status === 204) {
    return undefined as T;
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => request<any>("/api/health"),
  scenarios: () => request<any[]>("/api/scenarios"),
  getScenario: (id: string) => request<any>(`/api/scenarios/${id}`),
  createScenario: (body: any) =>
    request<any>("/api/scenarios", { method: "POST", body: JSON.stringify(body) }),
  drones: (scenarioId?: string) =>
    request<any[]>(scenarioId ? `/api/drones?scenario_id=${scenarioId}` : "/api/drones"),
  simulations: () => request<any[]>("/api/simulations"),
  createSimulation: (body: any) =>
    request<any>("/api/simulations", { method: "POST", body: JSON.stringify(body) }),
  getSimulationState: (id: string) => request<any>(`/api/simulations/${id}/state`),
  stepSimulation: (id: string, dtSeconds = 2.0) =>
    request<any>(`/api/simulations/${id}/step?dt_seconds=${dtSeconds}`, { method: "POST" }),
  pauseSimulation: (id: string) =>
    request<any>(`/api/simulations/${id}/pause`, { method: "POST" }),
  resumeSimulation: (id: string) =>
    request<any>(`/api/simulations/${id}/resume`, { method: "POST" }),
  resetSimulation: (id: string) =>
    request<any>(`/api/simulations/${id}/reset`, { method: "POST" }),
  updateSimulationSpeed: (id: string, speedMultiplier: number) =>
    request<any>(`/api/simulations/${id}/speed`, {
      method: "POST",
      body: JSON.stringify({ speed_multiplier: speedMultiplier }),
    }),
  injectFault: (id: string, droneId: string, faultMode = "motor_degradation") =>
    request<any>(`/api/simulations/${id}/inject-fault`, {
      method: "POST",
      body: JSON.stringify({ drone_id: droneId, fault_mode: faultMode }),
    }),
  quantumOptimize: (body: any) =>
    request<any>("/api/quantum/optimize", { method: "POST", body: JSON.stringify(body) }),
  quantumBenchmark: (body: any) =>
    request<any>("/api/quantum/benchmark", { method: "POST", body: JSON.stringify(body) }),
  quantumResults: () => request<any[]>("/api/quantum/results"),
  aiModels: () => request<any>("/api/ai/models"),
  aiMetrics: () => request<any>("/api/ai/metrics"),
  aiTrain: (body: any) =>
    request<any>("/api/ai/train", { method: "POST", body: JSON.stringify(body) }),
  aiPredict: (body: any) =>
    request<any>("/api/ai/predict", { method: "POST", body: JSON.stringify(body) }),
  analyticsOverview: () => request<any>("/api/analytics/overview"),
};
