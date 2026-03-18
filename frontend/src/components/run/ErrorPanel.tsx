import { useRunMonitorStore } from "../../stores/run-monitor-store";

export function ErrorPanel() {
  const errors = useRunMonitorStore((s) => s.errors);

  if (errors.length === 0) return null;

  return (
    <div className="rounded-lg border border-red-200 bg-red-50 p-4">
      <h3 className="mb-2 text-sm font-semibold text-red-700">
        Errors ({errors.length})
      </h3>
      <div className="max-h-48 space-y-1 overflow-y-auto">
        {errors.map((err, i) => (
          <div
            key={i}
            className="flex items-start gap-2 rounded bg-white/60 px-3 py-2 text-sm"
          >
            <span className="mt-0.5 h-2 w-2 flex-shrink-0 rounded-full bg-red-500" />
            <div>
              <span className="font-medium text-red-800">
                Step {err.stepNumber}
              </span>
              {err.wellId && (
                <span className="ml-1 text-red-600">@ {err.wellId}</span>
              )}
              <p className="text-red-600">{err.message}</p>
              <span className="text-xs text-red-400">
                {new Date(err.timestamp).toLocaleTimeString()}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
