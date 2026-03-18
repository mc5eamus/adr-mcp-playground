import type { AuditRecord } from "../../api/audit";

interface AuditTableProps {
  records: AuditRecord[];
  onSelect: (record: AuditRecord) => void;
}

export function AuditTable({ records, onSelect }: AuditTableProps) {
  return (
    <table className="min-w-full divide-y divide-gray-200">
      <thead className="bg-gray-50">
        <tr>
          <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">
            Timestamp
          </th>
          <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">
            Actor
          </th>
          <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">
            Action
          </th>
          <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">
            Entity
          </th>
          <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">
            ID
          </th>
          <th className="px-4 py-3 text-right text-xs font-medium uppercase text-gray-500">
            Details
          </th>
        </tr>
      </thead>
      <tbody className="divide-y divide-gray-200 bg-white">
        {records.map((r) => (
          <tr key={r.id} className="hover:bg-gray-50">
            <td className="px-4 py-3 text-sm text-gray-500">
              {r.timestamp
                ? new Date(r.timestamp).toLocaleString()
                : "—"}
            </td>
            <td className="px-4 py-3 text-sm text-gray-900">{r.actor}</td>
            <td className="px-4 py-3 text-sm">
              <span
                className={`inline-block rounded-full px-2 py-0.5 text-xs font-medium ${
                  r.actionType === "create"
                    ? "bg-green-100 text-green-700"
                    : r.actionType === "delete"
                      ? "bg-red-100 text-red-700"
                      : "bg-blue-100 text-blue-700"
                }`}
              >
                {r.actionType}
              </span>
            </td>
            <td className="px-4 py-3 text-sm text-gray-500">
              {r.targetEntity}
            </td>
            <td className="px-4 py-3 text-sm text-gray-500">{r.targetId}</td>
            <td className="px-4 py-3 text-right text-sm">
              <button
                onClick={() => onSelect(r)}
                className="text-lab-600 hover:text-lab-800"
              >
                View
              </button>
            </td>
          </tr>
        ))}
        {records.length === 0 && (
          <tr>
            <td
              colSpan={6}
              className="px-4 py-6 text-center text-sm text-gray-400"
            >
              No audit records found.
            </td>
          </tr>
        )}
      </tbody>
    </table>
  );
}
