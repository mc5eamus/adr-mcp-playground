import { useDashboardData } from "../api/dashboard";
import { DeviceStatusCard } from "../components/dashboard/DeviceStatusCard";
import { ActiveRunsPanel } from "../components/dashboard/ActiveRunsPanel";
import { RecentAlertsPanel } from "../components/dashboard/RecentAlertsPanel";

export default function Dashboard() {
  const { data, isLoading } = useDashboardData();

  if (isLoading) return <div className="text-gray-500">Loading dashboard…</div>;

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Dashboard</h2>
      <div className="grid grid-cols-3 gap-4">
        <DeviceStatusCard deviceCount={data?.deviceCount ?? 0} />
        <ActiveRunsPanel
          activeRuns={data?.activeRuns ?? 0}
          totalRuns={data?.runCount ?? 0}
        />
        <div className="rounded-lg border border-gray-200 bg-white p-4">
          <div className="text-sm font-medium text-gray-500">System</div>
          <div className="mt-1 text-3xl font-bold text-green-600">OK</div>
          <div className="mt-1 text-xs text-gray-400">All systems operational</div>
        </div>
      </div>
      <RecentAlertsPanel recentRuns={data?.recentRuns ?? []} />
    </div>
  );
}
