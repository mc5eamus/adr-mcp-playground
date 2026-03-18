import { useMemo } from "react";
import { PlateGrid } from "../plate/PlateGrid";
import { PlateGridLegend } from "../plate/PlateGridLegend";
import { generateWellGrid } from "../../lib/plate-coordinates";
import { useRunMonitorStore, type WellMonitorStatus } from "../../stores/run-monitor-store";
import type { ContentType, WellData, WellStatus } from "../plate/plate-grid.types";

interface LivePlateGridProps {
  format: "96" | "384";
}

function monitorStatusToWellStatus(ms: WellMonitorStatus): WellStatus {
  switch (ms) {
    case "completed":
    case "dispensed":
      return "completed";
    case "failed":
      return "failed";
    case "aspirated":
      return "in_progress";
    default:
      return "empty";
  }
}

function monitorStatusToContentType(ms: WellMonitorStatus): ContentType {
  if (ms === "idle") return "empty";
  return "sample"; // Wells involved in transfers show as sample-colored
}

export function LivePlateGrid({ format }: LivePlateGridProps) {
  const wellStates = useRunMonitorStore((s) => s.wellStates);

  const rows = format === "96" ? 8 : 16;
  const columns = format === "96" ? 12 : 24;
  const allWells = generateWellGrid(format);

  const wells: WellData[] = useMemo(
    () =>
      allWells.map((wellId, i) => {
        const monitorStatus = wellStates.get(wellId) ?? "idle";
        return {
          wellId,
          row: Math.floor(i / columns),
          column: i % columns,
          status: monitorStatusToWellStatus(monitorStatus),
          contentType: monitorStatusToContentType(monitorStatus),
        };
      }),
    [allWells, wellStates, columns],
  );

  return (
    <div className="space-y-3">
      <PlateGrid
        rows={rows}
        columns={columns}
        wells={wells}
        compact={format === "384"}
      />
      <PlateGridLegend mode="status" />
    </div>
  );
}
