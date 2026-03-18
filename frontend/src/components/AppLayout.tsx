import { NavLink, Outlet } from "react-router-dom";
import { PATHS } from "../routes/paths";

const NAV_ITEMS = [
  { to: PATHS.DASHBOARD, label: "Dashboard" },
  { to: PATHS.PLATE_TEMPLATES, label: "Plate Templates" },
  { to: PATHS.PROTOCOLS, label: "Protocols" },
  { to: "/plate-layout", label: "Plate Layout" },
  { to: PATHS.RUN_HISTORY, label: "Runs" },
  { to: PATHS.AUDIT_LOG, label: "Audit Log" },
  { to: PATHS.DEVICE_MANAGEMENT, label: "Devices" },
];

export function AppLayout() {
  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <aside className="flex w-56 flex-col border-r border-gray-200 bg-white">
        <div className="flex h-14 items-center border-b border-gray-200 px-4">
          <span className="text-lg font-semibold text-lab-700">
            Lab Dispenser
          </span>
        </div>
        <nav className="flex-1 space-y-1 p-2">
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `block rounded-md px-3 py-2 text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-lab-50 text-lab-700"
                    : "text-gray-600 hover:bg-gray-50 hover:text-gray-900"
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-auto">
        <div className="h-14 border-b border-gray-200 bg-white px-6 flex items-center">
          <h1 className="text-sm font-medium text-gray-500">
            Laboratory Liquid Dispenser Control Plane
          </h1>
        </div>
        <div className="p-6">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
