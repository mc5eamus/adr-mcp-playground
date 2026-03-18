import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../lib/api-client";
import type { Run } from "../types/run";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
function mapRun(data: any): Run {
  return {
    id: data.id,
    protocolId: data.protocol_id,
    operator: data.operator,
    assignedDeviceId: data.assigned_device_id,
    plateAssignments: data.plate_assignments,
    positionMapping: data.position_mapping,
    transferPlan: data.transfer_plan,
    status: data.status,
    createdAt: data.created_at,
    startedAt: data.started_at,
    completedAt: data.completed_at,
    executionLog: data.execution_log,
    summaryResult: data.summary_result,
  };
}

export function useRunHistory() {
  return useQuery({
    queryKey: ["run-history"],
    queryFn: async (): Promise<Run[]> => {
      const { data } = await apiClient.get("/runs/");
      return data.map(mapRun);
    },
  });
}

export function useRunDetail(id: number | null) {
  return useQuery({
    queryKey: ["run-history", id],
    queryFn: async (): Promise<Run> => {
      const { data } = await apiClient.get(`/runs/${id}`);
      return mapRun(data);
    },
    enabled: id !== null,
  });
}
