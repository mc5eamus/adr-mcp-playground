import { create } from "zustand";
import type { RunStatus } from "../types/run";

export type WellMonitorStatus =
  | "idle"
  | "aspirated"
  | "dispensed"
  | "completed"
  | "failed";

interface RunMonitorState {
  runId: number | null;
  runStatus: RunStatus | null;
  currentStep: number;
  totalSteps: number;
  completedSteps: number;
  wellStates: Map<string, WellMonitorStatus>;
  errors: Array<{
    stepNumber: number;
    wellId: string;
    message: string;
    timestamp: string;
  }>;

  // Actions
  setRunId: (runId: number | null) => void;
  setRunStatus: (status: RunStatus) => void;
  onStepStarted: (stepNumber: number) => void;
  onStepCompleted: (stepNumber: number) => void;
  onWellUpdated: (wellId: string, status: WellMonitorStatus) => void;
  onError: (stepNumber: number, wellId: string, message: string, timestamp: string) => void;
  setTotalSteps: (total: number) => void;
  reset: () => void;
}

/**
 * Zustand store for live run monitoring — ADR-003.
 * Updated directly from WebSocket handlers outside React components.
 */
export const useRunMonitorStore = create<RunMonitorState>((set) => ({
  runId: null,
  runStatus: null,
  currentStep: 0,
  totalSteps: 0,
  completedSteps: 0,
  wellStates: new Map(),
  errors: [],

  setRunId: (runId) => set({ runId }),

  setRunStatus: (status) => set({ runStatus: status }),

  onStepStarted: (stepNumber) => set({ currentStep: stepNumber }),

  onStepCompleted: (stepNumber) =>
    set((state) => ({
      currentStep: stepNumber,
      completedSteps: state.completedSteps + 1,
    })),

  onWellUpdated: (wellId, status) =>
    set((state) => {
      const next = new Map(state.wellStates);
      next.set(wellId, status);
      return { wellStates: next };
    }),

  onError: (stepNumber, wellId, message, timestamp) =>
    set((state) => ({
      errors: [...state.errors, { stepNumber, wellId, message, timestamp }],
    })),

  setTotalSteps: (total) => set({ totalSteps: total }),

  reset: () =>
    set({
      runId: null,
      runStatus: null,
      currentStep: 0,
      totalSteps: 0,
      completedSteps: 0,
      wellStates: new Map(),
      errors: [],
    }),
}));
