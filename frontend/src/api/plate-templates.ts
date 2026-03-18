import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../lib/api-client";
import type { PlateTemplate, PlateTemplateCreate } from "../types/plate-template";

const QUERY_KEY = ["plate-templates"] as const;

/** Fetch all plate templates — ADR-006 */
export function usePlateTemplates() {
  return useQuery({
    queryKey: QUERY_KEY,
    queryFn: async (): Promise<PlateTemplate[]> => {
      const { data } = await apiClient.get("/plate-templates/");
      return data.map(mapResponse);
    },
  });
}

/** Create a new plate template */
export function useCreatePlateTemplate() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (body: PlateTemplateCreate) => {
      const { data } = await apiClient.post("/plate-templates/", body);
      return mapResponse(data);
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  });
}

/** Update an existing plate template */
export function useUpdatePlateTemplate() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({
      id,
      body,
    }: {
      id: number;
      body: PlateTemplateCreate;
    }) => {
      const { data } = await apiClient.put(`/plate-templates/${id}`, body);
      return mapResponse(data);
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  });
}

/** Delete a plate template */
export function useDeletePlateTemplate() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (id: number) => {
      await apiClient.delete(`/plate-templates/${id}`);
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  });
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
function mapResponse(data: any): PlateTemplate {
  return {
    id: data.id,
    name: data.name,
    formatType: data.format_type,
    rowCount: data.row_count,
    columnCount: data.column_count,
    wellNamingScheme: data.well_naming_scheme,
    maxVolumePerWellUl: data.max_volume_per_well_ul,
    metadata: data.metadata,
  };
}
