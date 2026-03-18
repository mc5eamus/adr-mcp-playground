import { useState } from "react";
import { useAssignWell, useClearWell } from "../../api/wells";

interface WellAssignmentPanelProps {
  plateInstanceId: number;
  selectedWells: Set<string>;
  onAssigned?: () => void;
}

type ContentType = "sample" | "reagent" | "control";

export function WellAssignmentPanel({
  plateInstanceId,
  selectedWells,
  onAssigned,
}: WellAssignmentPanelProps) {
  const assignWell = useAssignWell();
  const clearWell = useClearWell();

  const [contentType, setContentType] = useState<ContentType>("sample");
  const [name, setName] = useState("");
  const [volumeUl, setVolumeUl] = useState("");

  const handleAssign = () => {
    if (!name || selectedWells.size === 0) return;
    const volume = volumeUl ? parseFloat(volumeUl) : undefined;

    for (const wellId of selectedWells) {
      assignWell.mutate({
        plateInstanceId,
        wellId,
        contentType,
        name,
        volumeUl: volume,
      });
    }
    onAssigned?.();
  };

  const handleClear = () => {
    for (const wellId of selectedWells) {
      clearWell.mutate({ plateInstanceId, wellId });
    }
    onAssigned?.();
  };

  return (
    <div className="rounded-lg border border-gray-200 bg-white p-4 space-y-3">
      <h3 className="text-sm font-semibold text-gray-700">
        Well Assignment
        {selectedWells.size > 0 && (
          <span className="ml-2 text-xs font-normal text-gray-400">
            ({selectedWells.size} well{selectedWells.size > 1 ? "s" : ""}{" "}
            selected)
          </span>
        )}
      </h3>

      <div className="grid grid-cols-4 gap-3">
        <label className="block">
          <span className="text-xs text-gray-500">Type</span>
          <select
            value={contentType}
            onChange={(e) => setContentType(e.target.value as ContentType)}
            className="mt-0.5 block w-full rounded border border-gray-300 px-2 py-1.5 text-sm"
          >
            <option value="sample">Sample</option>
            <option value="reagent">Reagent</option>
            <option value="control">Control</option>
          </select>
        </label>
        <label className="block">
          <span className="text-xs text-gray-500">Name</span>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="e.g. Sample-1"
            className="mt-0.5 block w-full rounded border border-gray-300 px-2 py-1.5 text-sm"
          />
        </label>
        <label className="block">
          <span className="text-xs text-gray-500">Volume (µL)</span>
          <input
            type="number"
            min={0}
            step="any"
            value={volumeUl}
            onChange={(e) => setVolumeUl(e.target.value)}
            placeholder="Optional"
            className="mt-0.5 block w-full rounded border border-gray-300 px-2 py-1.5 text-sm"
          />
        </label>
        <div className="flex items-end gap-2">
          <button
            onClick={handleAssign}
            disabled={!name || selectedWells.size === 0 || assignWell.isPending}
            className="rounded bg-lab-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-lab-700 disabled:opacity-50"
          >
            Assign
          </button>
          <button
            onClick={handleClear}
            disabled={selectedWells.size === 0 || clearWell.isPending}
            className="rounded border border-gray-300 px-3 py-1.5 text-sm font-medium text-gray-600 hover:bg-gray-50 disabled:opacity-50"
          >
            Clear
          </button>
        </div>
      </div>

      {selectedWells.size === 0 && (
        <p className="text-xs text-gray-400">
          Click wells on the plate grid to select them, then assign content here.
        </p>
      )}
    </div>
  );
}
