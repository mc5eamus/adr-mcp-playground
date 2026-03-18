import { useRef } from "react";
import { apiClient } from "../../lib/api-client";

interface ImportExportButtonsProps {
  plateInstanceId: number;
  onImported?: () => void;
}

export function ImportExportButtons({
  plateInstanceId,
  onImported,
}: ImportExportButtonsProps) {
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleExportCsv = async () => {
    const { data } = await apiClient.get(
      `/plate-maps/${plateInstanceId}/export?format=csv`,
      { responseType: "blob" },
    );
    downloadBlob(data, `plate_${plateInstanceId}.csv`, "text/csv");
  };

  const handleExportJson = async () => {
    const { data } = await apiClient.get(
      `/plate-maps/${plateInstanceId}/export?format=json`,
      { responseType: "blob" },
    );
    downloadBlob(data, `plate_${plateInstanceId}.json`, "application/json");
  };

  const handleImport = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    await apiClient.post(
      `/plate-maps/${plateInstanceId}/import`,
      formData,
      { headers: { "Content-Type": "multipart/form-data" } },
    );
    onImported?.();
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  return (
    <div className="flex gap-2">
      <button
        onClick={handleExportCsv}
        className="rounded border border-gray-300 px-3 py-1.5 text-xs font-medium text-gray-600 hover:bg-gray-50"
      >
        Export CSV
      </button>
      <button
        onClick={handleExportJson}
        className="rounded border border-gray-300 px-3 py-1.5 text-xs font-medium text-gray-600 hover:bg-gray-50"
      >
        Export JSON
      </button>
      <label className="cursor-pointer rounded border border-gray-300 px-3 py-1.5 text-xs font-medium text-gray-600 hover:bg-gray-50">
        Import
        <input
          ref={fileInputRef}
          type="file"
          accept=".csv,.json"
          onChange={handleImport}
          className="hidden"
        />
      </label>
    </div>
  );
}

function downloadBlob(data: Blob, filename: string, mimeType: string) {
  const blob = new Blob([data], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}
