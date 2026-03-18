interface ActiveRunsPanelProps {
  activeRuns: number;
  totalRuns: number;
}

export function ActiveRunsPanel({
  activeRuns,
  totalRuns,
}: ActiveRunsPanelProps) {
  return (
    <div className="rounded-lg border border-gray-200 bg-white p-4">
      <div className="text-sm font-medium text-gray-500">Runs</div>
      <div className="mt-1 flex items-baseline gap-2">
        <span className="text-3xl font-bold text-lab-700">{activeRuns}</span>
        <span className="text-sm text-gray-400">active</span>
      </div>
      <div className="mt-1 text-xs text-gray-400">{totalRuns} total runs</div>
    </div>
  );
}
