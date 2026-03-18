export type PlateFormatType = "96" | "384";

export interface PlateTemplate {
  id: number;
  name: string;
  formatType: PlateFormatType;
  rowCount: number;
  columnCount: number;
  wellNamingScheme: string;
  maxVolumePerWellUl: number;
  metadata: Record<string, unknown> | null;
}

export interface PlateTemplateCreate {
  name: string;
  format_type: PlateFormatType;
  row_count: number;
  column_count: number;
  well_naming_scheme?: string;
  max_volume_per_well_ul: number;
  metadata?: Record<string, unknown> | null;
}
