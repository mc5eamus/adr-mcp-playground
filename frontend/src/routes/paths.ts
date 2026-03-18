/**
 * Typed route path constants — ADR-004.
 * All route paths defined in one place; no hardcoded strings elsewhere.
 */
export const PATHS = {
  DASHBOARD: "/",
  PLATE_TEMPLATES: "/plate-templates",
  PROTOCOL_EDITOR: "/protocols/:protocolId?",
  PROTOCOLS: "/protocols",
  PLATE_LAYOUT: "/plate-layout/:plateId?",
  RUN_SETUP: "/runs/new",
  LIVE_RUN: "/runs/:runId/live",
  RUN_HISTORY: "/runs",
  AUDIT_LOG: "/audit",
  DEVICE_MANAGEMENT: "/admin/devices",
  ADMIN_SETTINGS: "/admin/settings",
  LOGIN: "/login",
} as const;
