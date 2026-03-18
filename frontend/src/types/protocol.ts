export type ApprovalState =
  | "draft"
  | "pending_review"
  | "approved"
  | "rejected"
  | "archived";

export interface StepDefinition {
  step_number?: number;
  transfer_mode?: "explicit" | "well_list" | "full_plate";
  source_plate?: string;
  target_plate?: string;
  source_well?: string;
  target_well?: string;
  source_wells?: string[];
  target_wells?: string[];
  volume_ul: number;
  liquid_type?: string;
  aspirate_speed?: number | null;
  dispense_speed?: number | null;
  mix_before?: boolean;
  mix_after?: boolean;
  tip_strategy?: string;
}

export interface Protocol {
  id: number;
  name: string;
  version: number;
  description: string;
  supportedPlateFormats: string[];
  liquidClasses: string[];
  validationRules: Record<string, unknown> | null;
  stepDefinitions: StepDefinition[];
  approvalState: ApprovalState;
}

export interface ProtocolCreate {
  name: string;
  description?: string;
  supported_plate_formats?: string[];
  liquid_classes?: string[];
  validation_rules?: Record<string, unknown> | null;
  step_definitions?: StepDefinition[];
}
