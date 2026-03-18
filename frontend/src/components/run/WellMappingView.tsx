import { PlateGrid } from "../plate/PlateGrid";
import { generateWellGrid } from "../../lib/plate-coordinates";
import type { WellData } from "../plate/plate-grid.types";

interface WellMappingViewProps {
  sourceWells: string[];
  targetWells: string[];
  format: "96" | "384";
}

/**
 * Shows source and target plate grids side-by-side,
 * highlighting wells involved in transfers.
 */
export function WellMappingView({
  sourceWells,
  targetWells,
  format,
}: WellMappingViewProps) {
  const rows = format === "96" ? 8 : 16;
  const columns = format === "96" ? 12 : 24;
  const allWells = generateWellGrid(format);

  const sourceSet = new Set(sourceWells);
  const targetSet = new Set(targetWells);

  const makeWells = (
    highlightSet: Set<string>,
  ): WellData[] =>
    allWells.map((wellId, i) => ({
      wellId,
      row: Math.floor(i / columns),
      column: i % columns,
      status: highlightSet.has(wellId) ? "assigned" : "empty",
      contentType: highlightSet.has(wellId) ? "sample" : "empty",
    }));

  return (
    <div className="space-y-4">
      <span className="text-sm font-medium text-gray-700">
        Transfer Mapping Preview
      </span>
      <div className="flex gap-8">
        <div>
          <div className="mb-1 text-xs font-medium text-gray-500">
            Source Plate ({sourceWells.length} wells)
          </div>
          <PlateGrid
            rows={rows}
            columns={columns}
            wells={makeWells(sourceSet)}
            compact={format === "384"}
          />
        </div>
        <div className="flex items-center text-gray-400">→</div>
        <div>
          <div className="mb-1 text-xs font-medium text-gray-500">
            Target Plate ({targetWells.length} wells)
          </div>
          <PlateGrid
            rows={rows}
            columns={columns}
            wells={makeWells(targetSet)}
            compact={format === "384"}
          />
        </div>
      </div>
    </div>
  );
}
