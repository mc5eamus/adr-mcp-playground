import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../lib/api-client";
import type {
  ApprovalState,
  Protocol,
  ProtocolCreate,
} from "../types/protocol";

const QUERY_KEY = ["protocols"] as const;

export function useProtocols() {
  return useQuery({
    queryKey: QUERY_KEY,
    queryFn: async (): Promise<Protocol[]> => {
      const { data } = await apiClient.get("/protocols/");
      return data.map(mapResponse);
    },
  });
}

export function useProtocol(id: number | null) {
  return useQuery({
    queryKey: [...QUERY_KEY, id],
    queryFn: async (): Promise<Protocol> => {
      const { data } = await apiClient.get(`/protocols/${id}`);
      return mapResponse(data);
    },
    enabled: id !== null,
  });
}

export function useCreateProtocol() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (body: ProtocolCreate) => {
      const { data } = await apiClient.post("/protocols/", body);
      return mapResponse(data);
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  });
}

export function useUpdateProtocol() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, body }: { id: number; body: ProtocolCreate }) => {
      const { data } = await apiClient.put(`/protocols/${id}`, body);
      return mapResponse(data);
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  });
}

export function useDeleteProtocol() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (id: number) => {
      await apiClient.delete(`/protocols/${id}`);
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  });
}

export function useTransitionApproval() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({
      id,
      approvalState,
    }: {
      id: number;
      approvalState: ApprovalState;
    }) => {
      const { data } = await apiClient.post(`/protocols/${id}/approval`, {
        approval_state: approvalState,
      });
      return mapResponse(data);
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  });
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
function mapResponse(data: any): Protocol {
  return {
    id: data.id,
    name: data.name,
    version: data.version,
    description: data.description,
    supportedPlateFormats: data.supported_plate_formats,
    liquidClasses: data.liquid_classes,
    validationRules: data.validation_rules,
    stepDefinitions: data.step_definitions,
    approvalState: data.approval_state,
  };
}
