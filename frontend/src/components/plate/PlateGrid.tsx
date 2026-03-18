import { useMemo } from "react";
import { rowToLetter } from "../../lib/plate-coordinates";
import type { PlateGridProps } from "./plate-grid.types";
import { WellCell } from "./WellCell";

/**
 * Interactive plate grid — renders a 96-well or 384-well plate.
 * Uses CSS Grid for layout per ADR-005 (Tailwind).
 */
export function PlateGrid({
  rows,
  columns,
  wells,
  onWellClick,
  onWellHover,
  selectedWells,
  compact = false,
}: PlateGridProps) {
  const wellMap = useMemo(() => {
    const map = new Map<string, (typeof wells)[number]>();
    for (const w of wells) {
      map.set(w.wellId, w);
    }
    return map;
  }, [wells]);

  const selected = selectedWells ?? new Set<string>();
  const gap = compact ? "gap-0.5" : "gap-1";

  return (
    <div className="inline-block">
      {/* Column headers */}
      <div
        className={`grid ${gap}`}
        style={{ gridTemplateColumns: `2rem repeat(${columns}, 1fr)` }}
      >
        <div /> {/* empty corner */}
        {Array.from({ length: columns }, (_, c) => (
          <div
            key={c}
            className="flex items-center justify-center text-xs font-medium text-gray-500"
          >
            {c + 1}
          </div>
        ))}
      </div>

      {/* Grid rows */}
      {Array.from({ length: rows }, (_, r) => (
        <div
          key={r}
          className={`grid ${gap}`}
          style={{ gridTemplateColumns: `2rem repeat(${columns}, 1fr)` }}
        >
          {/* Row label */}
          <div className="flex items-center justify-center text-xs font-medium text-gray-500">
            {rowToLetter(r)}
          </div>

          {/* Well cells */}
          {Array.from({ length: columns }, (_, c) => {
            const wellId = `${rowToLetter(r)}${String(c + 1).padStart(2, "0")}`;
            const well = wellMap.get(wellId);
            const defaultWell = {
              wellId,
              row: r,
              column: c,
              status: "empty" as const,
              contentType: "empty" as const,
            };
            return (
              <WellCell
                key={wellId}
                well={well ?? defaultWell}
                isSelected={selected.has(wellId)}
                compact={compact}
                onClick={onWellClick}
                onHover={onWellHover}
              />
            );
          })}
        </div>
      ))}
    </div>
  );
}
