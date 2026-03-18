import type { Run } from "../../types/run";

interface RunReviewDetailProps {
  run: Run;
  onClose: () => void;
}

export function RunReviewDetail({ run, onClose }: RunReviewDetailProps) {
  return (
    <div className="rounded-lg border border-gray-200 bg-white p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-gray-900">
          Run #{run.id} Details
        </h3>
        <button
          onClick={onClose}
          className="rounded border border-gray-300 px-3 py-1 text-sm text-gray-600 hover:bg-gray-50"
        >
          Back to list
        </button>
      </div>

      <div className="grid grid-cols-3 gap-4 text-sm">
        <div>
          <span className="font-medium text-gray-500">Status:</span>{" "}
          <span className="font-semibold">{run.status}</span>
        </div>
        <div>
          <span className="font-medium text-gray-500">Operator:</span>{" "}
          {run.operator || "—"}
        </div>
        <div>
          <span className="font-medium text-gray-500">Device:</span>{" "}
          {run.assignedDeviceId ? `#${run.assignedDeviceId}` : "—"}
        </div>
        <div>
          <span className="font-medium text-gray-500">Created:</span>{" "}
          {run.createdAt ? new Date(run.createdAt).toLocaleString() : "—"}
        </div>
        <div>
          <span className="font-medium text-gray-500">Started:</span>{" "}
          {run.startedAt ? new Date(run.startedAt).toLocaleString() : "—"}
        </div>
        <div>
          <span className="font-medium text-gray-500">Completed:</span>{" "}
          {run.completedAt ? new Date(run.completedAt).toLocaleString() : "—"}
        </div>
      </div>

      {run.plateAssignments.length > 0 && (
        <div>
          <h4 className="mb-1 text-sm font-semibold text-gray-700">
            Plate Assignments
          </h4>
          <pre className="max-h-40 overflow-auto rounded bg-gray-50 p-3 text-xs">
            {JSON.stringify(run.plateAssignments, null, 2)}
          </pre>
        </div>
      )}

      {run.executionLog.length > 0 && (
        <div>
          <h4 className="mb-1 text-sm font-semibold text-gray-700">
            Execution Log ({run.executionLog.length} entries)
          </h4>
          <pre className="max-h-60 overflow-auto rounded bg-gray-50 p-3 text-xs">
            {JSON.stringify(run.executionLog, null, 2)}
          </pre>
        </div>
      )}

      {run.summaryResult && (
        <div>
          <h4 className="mb-1 text-sm font-semibold text-gray-700">
            Summary Result
          </h4>
          <pre className="max-h-40 overflow-auto rounded bg-gray-50 p-3 text-xs">
            {JSON.stringify(run.summaryResult, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}
