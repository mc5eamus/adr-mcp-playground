import type { LegendItem } from "./well-colors";
import { CONTENT_LEGEND, STATUS_LEGEND } from "./well-colors";

interface PlateGridLegendProps {
  mode?: "status" | "content" | "both";
}

function LegendGroup({
  title,
  items,
}: {
  title: string;
  items: LegendItem[];
}) {
  return (
    <div>
      <span className="text-xs font-semibold text-gray-500">{title}</span>
      <div className="mt-1 flex flex-wrap gap-3">
        {items.map((item) => (
          <div key={item.label} className="flex items-center gap-1.5">
            <div
              className={`h-3 w-3 rounded-full border ${item.bgClass} ${item.borderClass}`}
            />
            <span className="text-xs text-gray-600">{item.label}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function PlateGridLegend({ mode = "both" }: PlateGridLegendProps) {
  return (
    <div className="space-y-2">
      {(mode === "content" || mode === "both") && (
        <LegendGroup title="Content Type" items={CONTENT_LEGEND} />
      )}
      {(mode === "status" || mode === "both") && (
        <LegendGroup title="Status" items={STATUS_LEGEND} />
      )}
    </div>
  );
}
