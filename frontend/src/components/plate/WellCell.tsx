import { useCallback, useState } from "react";
import type { WellData } from "./plate-grid.types";
import { getWellColorClasses } from "./well-colors";

interface WellCellProps {
  well: WellData;
  isSelected: boolean;
  compact: boolean;
  onClick?: (wellId: string) => void;
  onHover?: (wellId: string | null) => void;
}

export function WellCell({
  well,
  isSelected,
  compact,
  onClick,
  onHover,
}: WellCellProps) {
  const [isHovered, setIsHovered] = useState(false);

  const handleMouseEnter = useCallback(() => {
    setIsHovered(true);
    onHover?.(well.wellId);
  }, [well.wellId, onHover]);

  const handleMouseLeave = useCallback(() => {
    setIsHovered(false);
    onHover?.(null);
  }, [onHover]);

  const handleClick = useCallback(() => {
    onClick?.(well.wellId);
  }, [well.wellId, onClick]);

  const sizeClass = compact ? "h-4 w-4" : "h-well w-well";
  const baseClass =
    "rounded-full border transition-all cursor-pointer flex items-center justify-center";

  const { bg, border } = getWellColorClasses(well.status, well.contentType);
  const selectedClass = isSelected ? "ring-2 ring-lab-500 ring-offset-1" : "";
  const hoverClass = isHovered ? "scale-110 shadow-md" : "";

  return (
    <div
      className={`${baseClass} ${sizeClass} ${bg} ${border} ${selectedClass} ${hoverClass}`}
      onClick={handleClick}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      title={`${well.wellId}${well.label ? ` — ${well.label}` : ""}${well.volume != null ? ` (${well.volume} µL)` : ""}`}
    >
      {!compact && well.label && (
        <span className="truncate text-[8px] font-medium text-white">
          {well.label}
        </span>
      )}
    </div>
  );
}
