interface RecentAlertsPanelProps {
  recentRuns: Array<{
    id: number;
    status: string;
    protocolId: number;
    createdAt: string | null;
  }>;
}

const STATUS_DOT: Record<string, string> = {
  completed: "bg-green-500",
  failed: "bg-red-500",
  running: "bg-blue-500",
  paused: "bg-yellow-500",
  idle: "bg-gray-400",
  cancelled: "bg-gray-400",
};

export function RecentAlertsPanel({ recentRuns }: RecentAlertsPanelProps) {
  return (
    <div className="rounded-lg border border-gray-200 bg-white p-4">
      <div className="mb-3 text-sm font-medium text-gray-500">
        Recent Runs
      </div>
      {recentRuns.length === 0 ? (
        <p className="text-sm text-gray-400">No runs yet.</p>
      ) : (
        <ul className="space-y-2">
          {recentRuns.map((r) => (
            <li key={r.id} className="flex items-center gap-2 text-sm">
              <span
                className={`h-2 w-2 rounded-full ${STATUS_DOT[r.status] ?? "bg-gray-300"}`}
              />
              <span className="text-gray-700">Run #{r.id}</span>
              <span className="text-gray-400">— {r.status}</span>
              {r.createdAt && (
                <span className="ml-auto text-xs text-gray-400">
                  {new Date(r.createdAt).toLocaleDateString()}
                </span>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
