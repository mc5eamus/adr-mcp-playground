import { useRunMonitorStore } from "../../stores/run-monitor-store";

export function CurrentStepIndicator() {
  const { currentStep, runStatus } = useRunMonitorStore();

  return (
    <div className="flex items-center gap-3">
      <div
        className={`h-3 w-3 rounded-full ${
          runStatus === "running"
            ? "animate-pulse bg-yellow-400"
            : runStatus === "completed"
              ? "bg-green-500"
              : runStatus === "failed"
                ? "bg-red-500"
                : runStatus === "paused"
                  ? "bg-orange-400"
                  : "bg-gray-300"
        }`}
      />
      <span className="text-sm text-gray-700">
        {runStatus === "running" && `Executing step ${currentStep}…`}
        {runStatus === "paused" && `Paused at step ${currentStep}`}
        {runStatus === "completed" && "Run completed"}
        {runStatus === "failed" && `Failed at step ${currentStep}`}
        {runStatus === "cancelled" && "Run cancelled"}
        {runStatus === "idle" && "Waiting to start"}
        {(runStatus === "ready" || runStatus === "validating") && "Preparing…"}
      </span>
    </div>
  );
}
