import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../lib/api-client";

interface DashboardData {
  deviceCount: number;
  runCount: number;
  activeRuns: number;
  recentRuns: Array<{
    id: number;
    status: string;
    protocolId: number;
    createdAt: string | null;
  }>;
}

export function useDashboardData() {
  return useQuery({
    queryKey: ["dashboard"],
    queryFn: async (): Promise<DashboardData> => {
      const [devicesRes, runsRes] = await Promise.all([
        apiClient.get("/devices/"),
        apiClient.get("/runs/"),
      ]);
      const runs = runsRes.data;
      return {
        deviceCount: devicesRes.data.length,
        runCount: runs.length,
        activeRuns: runs.filter(
          // eslint-disable-next-line @typescript-eslint/no-explicit-any
          (r: any) => r.status === "running" || r.status === "paused",
        ).length,
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        recentRuns: runs.slice(0, 5).map((r: any) => ({
          id: r.id,
          status: r.status,
          protocolId: r.protocol_id,
          createdAt: r.created_at,
        })),
      };
    },
    refetchInterval: 10_000,
  });
}
