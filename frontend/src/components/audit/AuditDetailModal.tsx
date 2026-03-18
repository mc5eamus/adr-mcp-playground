import type { AuditRecord } from "../../api/audit";

interface AuditDetailModalProps {
  record: AuditRecord;
  onClose: () => void;
}

export function AuditDetailModal({ record, onClose }: AuditDetailModalProps) {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/30">
      <div className="w-full max-w-2xl rounded-lg bg-white p-6 shadow-xl">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900">
            Audit Record #{record.id}
          </h3>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            &times;
          </button>
        </div>

        <div className="mb-4 grid grid-cols-2 gap-4 text-sm">
          <div>
            <span className="font-medium text-gray-500">Actor:</span>{" "}
            {record.actor}
          </div>
          <div>
            <span className="font-medium text-gray-500">Action:</span>{" "}
            {record.actionType}
          </div>
          <div>
            <span className="font-medium text-gray-500">Entity:</span>{" "}
            {record.targetEntity}
          </div>
          <div>
            <span className="font-medium text-gray-500">ID:</span>{" "}
            {record.targetId}
          </div>
          <div className="col-span-2">
            <span className="font-medium text-gray-500">Time:</span>{" "}
            {record.timestamp
              ? new Date(record.timestamp).toLocaleString()
              : "—"}
          </div>
          {record.reason && (
            <div className="col-span-2">
              <span className="font-medium text-gray-500">Reason:</span>{" "}
              {record.reason}
            </div>
          )}
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <h4 className="mb-1 text-xs font-semibold uppercase text-gray-400">
              Before
            </h4>
            <pre className="max-h-60 overflow-auto rounded bg-gray-50 p-3 text-xs text-gray-700">
              {record.beforeState
                ? JSON.stringify(record.beforeState, null, 2)
                : "—"}
            </pre>
          </div>
          <div>
            <h4 className="mb-1 text-xs font-semibold uppercase text-gray-400">
              After
            </h4>
            <pre className="max-h-60 overflow-auto rounded bg-gray-50 p-3 text-xs text-gray-700">
              {record.afterState
                ? JSON.stringify(record.afterState, null, 2)
                : "—"}
            </pre>
          </div>
        </div>

        <div className="mt-4 flex justify-end">
          <button
            onClick={onClose}
            className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
