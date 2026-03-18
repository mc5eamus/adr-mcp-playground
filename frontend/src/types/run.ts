export type RunStatus =
  | "idle"
  | "validating"
  | "ready"
  | "running"
  | "paused"
  | "completed"
  | "failed"
  | "cancelled";

export interface PlateAssignment {
  plate_id: number;
  role: string;
  template_id: number;
  label?: string;
}

export interface Run {
  id: number;
  protocolId: number;
  operator: string;
  assignedDeviceId: number | null;
  plateAssignments: PlateAssignment[];
  positionMapping: Record<string, string>;
  transferPlan: Record<string, unknown>[];
  status: RunStatus;
  createdAt: string | null;
  startedAt: string | null;
  completedAt: string | null;
  executionLog: Record<string, unknown>[];
  summaryResult: Record<string, unknown> | null;
}

export interface RunCreate {
  protocol_id: number;
  operator?: string;
  assigned_device_id?: number | null;
}

export interface RunAssignPlates {
  plate_assignments: PlateAssignment[];
  position_mapping: Record<string, string>;
}

export interface RunAssignDevice {
  device_id: number;
}
