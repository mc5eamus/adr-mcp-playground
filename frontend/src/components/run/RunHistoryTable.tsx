import type { Run } from "../../types/run";

interface RunHistoryTableProps {
  runs: Run[];
  onSelect: (run: Run) => void;
}

const STATUS_COLORS: Record<string, string> = {
  completed: "bg-green-100 text-green-700",
  failed: "bg-red-100 text-red-700",
  running: "bg-blue-100 text-blue-700",
  paused: "bg-yellow-100 text-yellow-700",
  cancelled: "bg-gray-100 text-gray-600",
  idle: "bg-gray-100 text-gray-500",
};

export function RunHistoryTable({ runs, onSelect }: RunHistoryTableProps) {
  return (
    <table className="min-w-full divide-y divide-gray-200">
      <thead className="bg-gray-50">
        <tr>
          <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">ID</th>
          <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Protocol</th>
          <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Operator</th>
          <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Status</th>
          <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Created</th>
          <th className="px-4 py-3 text-right text-xs font-medium uppercase text-gray-500">Details</th>
        </tr>
      </thead>
      <tbody className="divide-y divide-gray-200 bg-white">
        {runs.map((r) => (
          <tr key={r.id} className="hover:bg-gray-50">
            <td className="px-4 py-3 text-sm text-gray-900">#{r.id}</td>
            <td className="px-4 py-3 text-sm text-gray-500">Protocol #{r.protocolId}</td>
            <td className="px-4 py-3 text-sm text-gray-500">{r.operator || "—"}</td>
            <td className="px-4 py-3 text-sm">
              <span className={`inline-block rounded-full px-2 py-0.5 text-xs font-medium ${STATUS_COLORS[r.status] ?? "bg-gray-100 text-gray-500"}`}>
                {r.status}
              </span>
            </td>
            <td className="px-4 py-3 text-sm text-gray-500">
              {r.createdAt ? new Date(r.createdAt).toLocaleString() : "—"}
            </td>
            <td className="px-4 py-3 text-right text-sm">
              <button onClick={() => onSelect(r)} className="text-lab-600 hover:text-lab-800">
                View
              </button>
            </td>
          </tr>
        ))}
        {runs.length === 0 && (
          <tr>
            <td colSpan={6} className="px-4 py-6 text-center text-sm text-gray-400">
              No runs yet.
            </td>
          </tr>
        )}
      </tbody>
    </table>
  );
}
