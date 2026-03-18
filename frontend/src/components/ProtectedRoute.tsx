import { Navigate, Outlet } from "react-router-dom";
import { useAuthStore } from "../stores/auth-store";

interface ProtectedRouteProps {
  requiredRole?: string;
}

/**
 * Auth guard wrapper — ADR-004.
 * Checks authentication and optionally a required role.
 */
export function ProtectedRoute({ requiredRole }: ProtectedRouteProps) {
  const { isAuthenticated, role } = useAuthStore();

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (requiredRole && role !== requiredRole && role !== "admin") {
    return <Navigate to="/" replace />;
  }

  return <Outlet />;
}
