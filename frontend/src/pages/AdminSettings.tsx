import { UserManagement } from "../components/admin/UserManagement";

export default function AdminSettings() {
  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Admin Settings</h2>
      <div className="rounded-lg border border-gray-200 bg-white p-4">
        <UserManagement />
      </div>
    </div>
  );
}
