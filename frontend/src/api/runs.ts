import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../lib/api-client";
import type {
  Run,
  RunAssignDevice,
  RunAssignPlates,
  RunCreate,
} from "../types/run";

const QUERY_KEY = ["runs"] as const;

export function useRuns() {
  return useQuery({
    queryKey: QUERY_KEY,
    queryFn: async (): Promise<Run[]> => {
      const { data } = await apiClient.get("/runs/");
      return data.map(mapResponse);
    },
  });
}

export function useRun(id: number | null) {
  return useQuery({
    queryKey: [...QUERY_KEY, id],
    queryFn: async (): Promise<Run> => {
      const { data } = await apiClient.get(`/runs/${id}`);
      return mapResponse(data);
    },
    enabled: id !== null,
  });
}

export function useCreateRun() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (body: RunCreate) => {
      const { data } = await apiClient.post("/runs/", body);
      return mapResponse(data);
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  });
}

export function useAssignPlates() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({
      runId,
      body,
    }: {
      runId: number;
      body: RunAssignPlates;
    }) => {
      const { data } = await apiClient.put(`/runs/${runId}/plates`, body);
      return mapResponse(data);
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  });
}

export function useAssignDevice() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({
      runId,
      body,
    }: {
      runId: number;
      body: RunAssignDevice;
    }) => {
      const { data } = await apiClient.put(`/runs/${runId}/device`, body);
      return mapResponse(data);
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  });
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
function mapResponse(data: any): Run {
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
