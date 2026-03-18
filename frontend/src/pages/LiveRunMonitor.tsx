import { useEffect } from "react";
import { useParams } from "react-router-dom";
import { useRunMonitorStore } from "../stores/run-monitor-store";
import {
  connectRunWebSocket,
  disconnectRunWebSocket,
} from "../lib/run-websocket";
import { RunProgressBar } from "../components/run/RunProgressBar";
import { CurrentStepIndicator } from "../components/run/CurrentStepIndicator";
import { RunControlButtons } from "../components/run/RunControlButtons";
import { LivePlateGrid } from "../components/run/LivePlateGrid";
import { ErrorPanel } from "../components/run/ErrorPanel";

export default function LiveRunMonitor() {
  const { runId } = useParams<{ runId: string }>();
  const runIdNum = runId ? parseInt(runId, 10) : null;
  const { runStatus, reset } = useRunMonitorStore();

  useEffect(() => {
    if (runIdNum) {
      connectRunWebSocket(runIdNum);
    }
    return () => {
      disconnectRunWebSocket();
      reset();
    };
  }, [runIdNum, reset]);

  if (!runIdNum) {
    return <div className="text-gray-500">No run selected.</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-900">
          Live Run #{runIdNum}
        </h2>
        <RunControlButtons
          runStatus={runStatus}
          onStart={() => {
            /* TODO: POST /api/runs/{id}/start */
          }}
          onPause={() => {
            /* TODO: POST /api/runs/{id}/pause */
          }}
          onResume={() => {
            /* TODO: POST /api/runs/{id}/resume */
          }}
          onCancel={() => {
            /* TODO: POST /api/runs/{id}/cancel */
          }}
        />
      </div>

      <div className="rounded-lg border border-gray-200 bg-white p-4 space-y-4">
        <CurrentStepIndicator />
        <RunProgressBar />
      </div>

      <div className="rounded-lg border border-gray-200 bg-white p-4">
        <h3 className="mb-3 text-sm font-semibold text-gray-700">
          Plate Progress
        </h3>
        <LivePlateGrid format="96" />
      </div>

      <ErrorPanel />
    </div>
  );
}
