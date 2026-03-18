import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../lib/api-client";

export interface WellData {
  id: number | null;
  plate_instance_id: number;
  well_id: string;
  row: number;
  column: number;
  contents: string | null;
  assigned_sample_or_reagent: string | null;
  expected_volume_ul: number | null;
  current_volume_ul: number | null;
  status: string;
  flags: string[];
}

const wellsKey = (plateId: number) => ["wells", plateId] as const;

export function useWellsByPlate(plateInstanceId: number | null) {
  return useQuery({
    queryKey: wellsKey(plateInstanceId ?? 0),
    queryFn: async (): Promise<WellData[]> => {
      const { data } = await apiClient.get(
        `/plates/${plateInstanceId}/wells/`,
      );
      return data;
    },
    enabled: plateInstanceId !== null,
  });
}

export function useAssignWell() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({
      plateInstanceId,
      wellId,
      contentType,
      name,
      volumeUl,
    }: {
      plateInstanceId: number;
      wellId: string;
      contentType: "sample" | "reagent" | "control";
      name: string;
      volumeUl?: number;
    }) => {
      const { data } = await apiClient.put(
        `/plates/${plateInstanceId}/wells/${wellId}`,
        {
          well_id: wellId,
          content_type: contentType,
          name,
          volume_ul: volumeUl,
        },
      );
      return data as WellData;
    },
    onSuccess: (_data, variables) =>
      queryClient.invalidateQueries({
        queryKey: wellsKey(variables.plateInstanceId),
      }),
  });
}

export function useClearWell() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({
      plateInstanceId,
      wellId,
    }: {
      plateInstanceId: number;
      wellId: string;
    }) => {
      const { data } = await apiClient.delete(
        `/plates/${plateInstanceId}/wells/${wellId}`,
      );
      return data as WellData;
    },
    onSuccess: (_data, variables) =>
      queryClient.invalidateQueries({
        queryKey: wellsKey(variables.plateInstanceId),
      }),
  });
}
