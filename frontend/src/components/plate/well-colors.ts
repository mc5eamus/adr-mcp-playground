import type { ContentType, WellStatus } from "./plate-grid.types";

/**
 * Well color mappings — Tailwind classes matching tailwind.config.ts well tokens.
 */

export const STATUS_COLORS: Record<WellStatus, { bg: string; border: string }> =
  {
    empty: { bg: "bg-well-empty", border: "border-gray-300" },
    assigned: { bg: "bg-blue-100", border: "border-blue-400" },
    in_progress: { bg: "bg-well-in-progress", border: "border-yellow-500" },
    completed: { bg: "bg-well-completed", border: "border-green-500" },
    failed: { bg: "bg-well-failed", border: "border-red-500" },
    skipped: { bg: "bg-gray-200", border: "border-gray-400" },
  };

export const CONTENT_COLORS: Record<
  ContentType,
  { bg: string; border: string }
> = {
  empty: { bg: "bg-well-empty", border: "border-gray-300" },
  sample: { bg: "bg-well-sample", border: "border-blue-400" },
  reagent: { bg: "bg-well-reagent", border: "border-emerald-400" },
  control: { bg: "bg-well-control", border: "border-amber-400" },
};

export interface LegendItem {
  label: string;
  bgClass: string;
  borderClass: string;
}

export const STATUS_LEGEND: LegendItem[] = [
  { label: "Empty", bgClass: "bg-well-empty", borderClass: "border-gray-300" },
  {
    label: "Assigned",
    bgClass: "bg-blue-100",
    borderClass: "border-blue-400",
  },
  {
    label: "In Progress",
    bgClass: "bg-well-in-progress",
    borderClass: "border-yellow-500",
  },
  {
    label: "Completed",
    bgClass: "bg-well-completed",
    borderClass: "border-green-500",
  },
  {
    label: "Failed",
    bgClass: "bg-well-failed",
    borderClass: "border-red-500",
  },
  { label: "Skipped", bgClass: "bg-gray-200", borderClass: "border-gray-400" },
];

export const CONTENT_LEGEND: LegendItem[] = [
  { label: "Empty", bgClass: "bg-well-empty", borderClass: "border-gray-300" },
  {
    label: "Sample",
    bgClass: "bg-well-sample",
    borderClass: "border-blue-400",
  },
  {
    label: "Reagent",
    bgClass: "bg-well-reagent",
    borderClass: "border-emerald-400",
  },
  {
    label: "Control",
    bgClass: "bg-well-control",
    borderClass: "border-amber-400",
  },
];

/**
 * Resolve the display color classes for a well based on its status and content type.
 * Status takes priority over content type when the well is in a run state.
 */
export function getWellColorClasses(
  status: WellStatus,
  contentType: ContentType,
): { bg: string; border: string } {
  if (status !== "empty" && status !== "assigned") {
    return STATUS_COLORS[status];
  }
  if (contentType !== "empty") {
    return CONTENT_COLORS[contentType];
  }
  return STATUS_COLORS[status];
}
