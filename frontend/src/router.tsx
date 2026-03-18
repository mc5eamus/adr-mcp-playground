import { lazy, Suspense } from "react";
import { createBrowserRouter, Navigate } from "react-router-dom";
import { AppLayout } from "./components/AppLayout";
import { PageSkeleton } from "./components/PageSkeleton";
import { PATHS } from "./routes/paths";

/**
 * Centralised route configuration — ADR-004.
 * All routes lazy-loaded at route boundaries — ADR-007.
 */

const Dashboard = lazy(() => import("./pages/Dashboard"));
const PlateTemplateManager = lazy(() => import("./pages/PlateTemplateManager"));
const ProtocolEditor = lazy(() => import("./pages/ProtocolEditor"));
const PlateLayoutViewer = lazy(() => import("./pages/PlateLayoutViewer"));
const RunSetup = lazy(() => import("./pages/RunSetup"));
const LiveRunMonitor = lazy(() => import("./pages/LiveRunMonitor"));
const AuditLogViewer = lazy(() => import("./pages/AuditLogViewer"));
const RunHistory = lazy(() => import("./pages/RunHistory"));
const Login = lazy(() => import("./pages/Login"));
const AdminSettings = lazy(() => import("./pages/AdminSettings"));
const DeviceManagement = lazy(() => import("./pages/DeviceManagement"));

export const router = createBrowserRouter([
  {
    element: <AppLayout />,
    children: [
      {
        path: PATHS.DASHBOARD,
        element: (
          <Suspense fallback={<PageSkeleton />}>
            <Dashboard />
          </Suspense>
        ),
      },
      {
        path: PATHS.PLATE_TEMPLATES,
        element: (
          <Suspense fallback={<PageSkeleton />}>
            <PlateTemplateManager />
          </Suspense>
        ),
      },
      {
        path: PATHS.PROTOCOLS,
        element: (
          <Suspense fallback={<PageSkeleton />}>
            <ProtocolEditor />
          </Suspense>
        ),
      },
      {
        path: PATHS.PLATE_LAYOUT,
        element: (
          <Suspense fallback={<PageSkeleton />}>
            <PlateLayoutViewer />
          </Suspense>
        ),
      },
      {
        path: PATHS.RUN_SETUP,
        element: (
          <Suspense fallback={<PageSkeleton />}>
            <RunSetup />
          </Suspense>
        ),
      },
      {
        path: PATHS.LIVE_RUN,
        element: (
          <Suspense fallback={<PageSkeleton />}>
            <LiveRunMonitor />
          </Suspense>
        ),
      },
      {
        path: PATHS.RUN_HISTORY,
        element: (
          <Suspense fallback={<PageSkeleton />}>
            <RunHistory />
          </Suspense>
        ),
      },
      {
        path: PATHS.AUDIT_LOG,
        element: (
          <Suspense fallback={<PageSkeleton />}>
            <AuditLogViewer />
          </Suspense>
        ),
      },
      {
        path: PATHS.DEVICE_MANAGEMENT,
        element: (
          <Suspense fallback={<PageSkeleton />}>
            <DeviceManagement />
          </Suspense>
        ),
      },
      {
        path: PATHS.ADMIN_SETTINGS,
        element: (
          <Suspense fallback={<PageSkeleton />}>
            <AdminSettings />
          </Suspense>
        ),
      },
      {
        path: "*",
        element: <Navigate to={PATHS.DASHBOARD} replace />,
      },
    ],
  },
  {
    path: PATHS.LOGIN,
    element: (
      <Suspense fallback={<PageSkeleton />}>
        <Login />
      </Suspense>
    ),
  },
]);
