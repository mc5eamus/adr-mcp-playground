import { useState } from "react";
import { useAuditRecords, type AuditRecord } from "../api/audit";
import { AuditTable } from "../components/audit/AuditTable";
import { AuditDetailModal } from "../components/audit/AuditDetailModal";

export default function AuditLogViewer() {
  const [offset, setOffset] = useState(0);
  const [entityFilter, setEntityFilter] = useState<string | null>(null);
  const [selectedRecord, setSelectedRecord] = useState<AuditRecord | null>(null);
  const limit = 50;

  const { data, isLoading, isError } = useAuditRecords({
    limit,
    offset,
    entity: entityFilter,
  });

  if (isLoading) return <div className="text-gray-500">Loading audit log…</div>;
  if (isError) return <div className="text-red-500">Failed to load audit log.</div>;

  const totalPages = data ? Math.ceil(data.total / limit) : 0;
  const currentPage = Math.floor(offset / limit) + 1;

  return (
    <div>
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-900">Audit Log</h2>
        <div className="flex items-center gap-2">
          <span className="text-xs text-gray-500">Filter:</span>
          <select
            value={entityFilter ?? ""}
            onChange={(e) => {
              setEntityFilter(e.target.value || null);
              setOffset(0);
            }}
            className="rounded border border-gray-300 px-2 py-1 text-sm"
          >
            <option value="">All entities</option>
            <option value="plate_template">Plate Templates</option>
            <option value="protocol">Protocols</option>
            <option value="run">Runs</option>
            <option value="device">Devices</option>
            <option value="well">Wells</option>
          </select>
        </div>
      </div>

      <div className="rounded-lg border border-gray-200 bg-white">
        <AuditTable records={data?.items ?? []} onSelect={setSelectedRecord} />
      </div>

      {totalPages > 1 && (
        <div className="mt-4 flex items-center justify-between text-sm text-gray-500">
          <span>
            Page {currentPage} of {totalPages} ({data?.total} records)
          </span>
          <div className="flex gap-2">
            <button
              onClick={() => setOffset(Math.max(0, offset - limit))}
              disabled={offset === 0}
              className="rounded border px-3 py-1 disabled:opacity-50"
            >
              Previous
            </button>
            <button
              onClick={() => setOffset(offset + limit)}
              disabled={currentPage >= totalPages}
              className="rounded border px-3 py-1 disabled:opacity-50"
            >
              Next
            </button>
          </div>
        </div>
      )}

      {selectedRecord && (
        <AuditDetailModal
          record={selectedRecord}
          onClose={() => setSelectedRecord(null)}
        />
      )}
    </div>
  );
}
