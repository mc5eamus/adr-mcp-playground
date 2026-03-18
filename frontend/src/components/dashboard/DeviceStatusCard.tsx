interface DeviceStatusCardProps {
  deviceCount: number;
}

export function DeviceStatusCard({ deviceCount }: DeviceStatusCardProps) {
  return (
    <div className="rounded-lg border border-gray-200 bg-white p-4">
      <div className="text-sm font-medium text-gray-500">Devices</div>
      <div className="mt-1 text-3xl font-bold text-lab-700">{deviceCount}</div>
      <div className="mt-1 text-xs text-gray-400">Registered devices</div>
    </div>
  );
}
