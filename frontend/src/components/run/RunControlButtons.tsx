import type { RunStatus } from "../../types/run";

interface RunControlButtonsProps {
  runStatus: RunStatus | null;
  onStart: () => void;
  onPause: () => void;
  onResume: () => void;
  onCancel: () => void;
}

export function RunControlButtons({
  runStatus,
  onStart,
  onPause,
  onResume,
  onCancel,
}: RunControlButtonsProps) {
  const isTerminal =
    runStatus === "completed" ||
    runStatus === "failed" ||
    runStatus === "cancelled";

  return (
    <div className="flex gap-2">
      {(runStatus === "idle" || runStatus === "ready") && (
        <button
          onClick={onStart}
          className="rounded-md bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700"
        >
          Start Run
        </button>
      )}
      {runStatus === "running" && (
        <button
          onClick={onPause}
          className="rounded-md bg-yellow-500 px-4 py-2 text-sm font-medium text-white hover:bg-yellow-600"
        >
          Pause
        </button>
      )}
      {runStatus === "paused" && (
        <button
          onClick={onResume}
          className="rounded-md bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700"
        >
          Resume
        </button>
      )}
      {!isTerminal && runStatus && (
        <button
          onClick={onCancel}
          className="rounded-md border border-red-300 px-4 py-2 text-sm font-medium text-red-600 hover:bg-red-50"
        >
          Cancel
        </button>
      )}
      {isTerminal && (
        <span
          className={`inline-flex items-center rounded-full px-3 py-1 text-sm font-medium ${
            runStatus === "completed"
              ? "bg-green-100 text-green-700"
              : runStatus === "failed"
                ? "bg-red-100 text-red-700"
                : "bg-gray-100 text-gray-600"
          }`}
        >
          {runStatus}
        </span>
      )}
    </div>
  );
}
