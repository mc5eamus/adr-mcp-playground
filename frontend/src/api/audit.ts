import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../lib/api-client";

export interface AuditRecord {
  id: number;
  actor: string;
  actionType: string;
  targetEntity: string;
  targetId: string;
  timestamp: string | null;
  beforeState: Record<string, unknown> | null;
  afterState: Record<string, unknown> | null;
  reason: string | null;
}

interface AuditListResponse {
  items: AuditRecord[];
  total: number;
  limit: number;
  offset: number;
}

export function useAuditRecords(params: {
  limit?: number;
  offset?: number;
  entity?: string | null;
}) {
  return useQuery({
    queryKey: ["audit", params],
    queryFn: async (): Promise<AuditListResponse> => {
      const queryParams = new URLSearchParams();
      if (params.limit) queryParams.set("limit", String(params.limit));
      if (params.offset) queryParams.set("offset", String(params.offset));
      if (params.entity) queryParams.set("entity", params.entity);
      const { data } = await apiClient.get(`/audit/?${queryParams}`);
      return {
        items: data.items.map(mapRecord),
        total: data.total,
        limit: data.limit,
        offset: data.offset,
      };
    },
  });
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
function mapRecord(data: any): AuditRecord {
  return {
    id: data.id,
    actor: data.actor,
    actionType: data.action_type,
    targetEntity: data.target_entity,
    targetId: data.target_id,
    timestamp: data.timestamp,
    beforeState: data.before_state,
    afterState: data.after_state,
    reason: data.reason,
  };
}
