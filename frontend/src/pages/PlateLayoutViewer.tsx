import { useState } from "react";
import { PlateGrid } from "../components/plate/PlateGrid";
import { PlateGridLegend } from "../components/plate/PlateGridLegend";
import { generateWellGrid } from "../lib/plate-coordinates";
import type { ContentType, WellData, WellStatus } from "../components/plate/plate-grid.types";

/** Assign demo content to a handful of wells for visualization testing. */
function makeDemoWells(
  wellIds: string[],
  columns: number,
): WellData[] {
  return wellIds.map((wellId, i) => {
    const row = Math.floor(i / columns);
    const column = i % columns;
    let contentType: ContentType = "empty";
    let status: WellStatus = "empty";
    let label: string | undefined;

    // Row A = samples, Row B = reagents, Row C = controls, Row D+ = demo statuses
    const rowLetter = wellId[0]!;
    if (rowLetter === "A") {
      contentType = "sample";
      status = "assigned";
      label = `S${column + 1}`;
    } else if (rowLetter === "B") {
      contentType = "reagent";
      status = "assigned";
      label = `R${column + 1}`;
    } else if (rowLetter === "C") {
      contentType = "control";
      status = "assigned";
      label = "CTL";
    } else if (rowLetter === "D" && column < 4) {
      contentType = "sample";
      status = "completed";
    } else if (rowLetter === "D" && column >= 4 && column < 6) {
      contentType = "sample";
      status = "failed";
    } else if (rowLetter === "D" && column >= 6 && column < 8) {
      contentType = "sample";
      status = "in_progress";
    }

    return { wellId, row, column, status, contentType, label };
  });
}

export default function PlateLayoutViewer() {
  const [format, setFormat] = useState<"96" | "384">("96");
  const [selectedWells, setSelectedWells] = useState<Set<string>>(new Set());

  const rows = format === "96" ? 8 : 16;
  const columns = format === "96" ? 12 : 24;

  const wellIds = generateWellGrid(format);
  const wells = makeDemoWells(wellIds, columns);

  const handleWellClick = (wellId: string) => {
    setSelectedWells((prev) => {
      const next = new Set(prev);
      if (next.has(wellId)) {
        next.delete(wellId);
      } else {
        next.add(wellId);
      }
      return next;
    });
  };

  return (
    <div>
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-900">Plate Layout</h2>
        <div className="flex gap-2">
          <button
            onClick={() => {
              setFormat("96");
              setSelectedWells(new Set());
            }}
            className={`rounded-md border px-3 py-1.5 text-sm font-medium ${
              format === "96"
                ? "border-lab-600 bg-lab-50 text-lab-700"
                : "border-gray-300 text-gray-500"
            }`}
          >
            96-well
          </button>
          <button
            onClick={() => {
              setFormat("384");
              setSelectedWells(new Set());
            }}
            className={`rounded-md border px-3 py-1.5 text-sm font-medium ${
              format === "384"
                ? "border-lab-600 bg-lab-50 text-lab-700"
                : "border-gray-300 text-gray-500"
            }`}
          >
            384-well
          </button>
        </div>
      </div>

      <div className="rounded-lg border border-gray-200 bg-white p-4">
        <PlateGrid
          rows={rows}
          columns={columns}
          wells={wells}
          onWellClick={handleWellClick}
          selectedWells={selectedWells}
          compact={format === "384"}
        />
      </div>

      <div className="mt-4 rounded-lg border border-gray-200 bg-white p-4">
        <PlateGridLegend />
      </div>

      {selectedWells.size > 0 && (
        <div className="mt-4 text-sm text-gray-600">
          Selected: {Array.from(selectedWells).sort().join(", ")}
        </div>
      )}
    </div>
  );
}
