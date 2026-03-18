export type WellStatus =
  | "empty"
  | "assigned"
  | "in_progress"
  | "completed"
  | "failed"
  | "skipped";

export type ContentType = "sample" | "reagent" | "control" | "empty";

export interface WellData {
  wellId: string;
  row: number;
  column: number;
  status: WellStatus;
  contentType: ContentType;
  label?: string;
  volume?: number;
  isSelected?: boolean;
  isHighlighted?: boolean;
}

export interface PlateGridProps {
  rows: number;
  columns: number;
  wells: WellData[];
  onWellClick?: (wellId: string) => void;
  onWellHover?: (wellId: string | null) => void;
  selectedWells?: Set<string>;
  compact?: boolean;
}
