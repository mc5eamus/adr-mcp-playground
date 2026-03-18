import { useRunMonitorStore } from "../../stores/run-monitor-store";

export function RunProgressBar() {
  const { completedSteps, totalSteps, runStatus } = useRunMonitorStore();

  const percentage =
    totalSteps > 0 ? Math.round((completedSteps / totalSteps) * 100) : 0;

  const barColor =
    runStatus === "completed"
      ? "bg-green-500"
      : runStatus === "failed"
        ? "bg-red-500"
        : "bg-lab-500";

  return (
    <div>
      <div className="mb-1 flex items-center justify-between text-xs text-gray-500">
        <span>
          {completedSteps} / {totalSteps} steps
        </span>
        <span>{percentage}%</span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-gray-200">
        <div
          className={`h-full rounded-full transition-all duration-300 ${barColor}`}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
}
