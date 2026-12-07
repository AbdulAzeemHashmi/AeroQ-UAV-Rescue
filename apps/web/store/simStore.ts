import { create } from "zustand";

interface SimStore {
  activeSimulationId: string | null;
  selectedScenarioId: string;
  isPolling: boolean;
  setActiveSimulationId: (id: string | null) => void;
  setSelectedScenarioId: (id: string) => void;
  setIsPolling: (polling: boolean) => void;
}

export const useSimStore = create<SimStore>((set) => ({
  activeSimulationId: null,
  selectedScenarioId: "scn-earthquake-01",
  isPolling: false,
  setActiveSimulationId: (id) => set({ activeSimulationId: id }),
  setSelectedScenarioId: (id) => set({ selectedScenarioId: id }),
  setIsPolling: (polling) => set({ isPolling: polling }),
}));
