import { useRunMonitorStore, type WellMonitorStatus } from "../stores/run-monitor-store";
import type { RunStatus } from "../types/run";

/**
 * WebSocket client for live run monitoring — ADR-003.
 * Connects to /ws/runs/{runId}, parses server events, and
 * updates the Zustand store directly (accessible outside React).
 */

let socket: WebSocket | null = null;
let reconnectTimer: ReturnType<typeof setTimeout> | null = null;
const RECONNECT_DELAY_MS = 2000;

export function connectRunWebSocket(runId: number): void {
  disconnectRunWebSocket();

  const store = useRunMonitorStore.getState();
  store.setRunId(runId);

  const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
  const host = window.location.host;
  const url = `${protocol}//${host}/ws/runs/${runId}`;

  socket = new WebSocket(url);

  socket.onopen = () => {
    // Connection established
  };

  socket.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      handleEvent(data);
    } catch {
      // Ignore malformed messages
    }
  };

  socket.onclose = () => {
    // Auto-reconnect if run is still active
    const currentStatus = useRunMonitorStore.getState().runStatus;
    if (
      currentStatus &&
      !["completed", "failed", "cancelled"].includes(currentStatus)
    ) {
      reconnectTimer = setTimeout(() => connectRunWebSocket(runId), RECONNECT_DELAY_MS);
    }
  };

  socket.onerror = () => {
    socket?.close();
  };
}

export function disconnectRunWebSocket(): void {
  if (reconnectTimer) {
    clearTimeout(reconnectTimer);
    reconnectTimer = null;
  }
  if (socket) {
    socket.onclose = null; // Prevent auto-reconnect
    socket.close();
    socket = null;
  }
}

function handleEvent(data: Record<string, unknown>): void {
  const store = useRunMonitorStore.getState();
  const eventType = data.event_type as string;

  switch (eventType) {
    case "step_started":
      store.onStepStarted(data.step_number as number);
      break;

    case "step_completed":
      store.onStepCompleted(data.step_number as number);
      break;

    case "well_updated":
      store.onWellUpdated(
        data.well_id as string,
        data.status as WellMonitorStatus,
      );
      break;

    case "run_status":
      store.setRunStatus(data.status as RunStatus);
      if (data.total_steps) {
        store.setTotalSteps(data.total_steps as number);
      }
      // Stop reconnecting if terminal state
      if (["completed", "failed", "cancelled"].includes(data.status as string)) {
        disconnectRunWebSocket();
      }
      break;

    case "error":
      store.onError(
        data.step_number as number,
        data.well_id as string,
        data.message as string,
        data.timestamp as string,
      );
      break;
  }
}
