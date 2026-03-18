# Detailed Step-Wise Implementation Plan

## Source
Derived from `plans/plan.md` — Laboratory Liquid Dispenser Control Plane.
Greenfield workspace — no existing code, only `.github/`, `.vscode/`, and `plans/`.

## File Tree Convention
- `backend/` — Python/FastAPI project
- `frontend/` — React/Vite/TypeScript project

## Implementation State Tracker

> **Current step:** Step 29 — Backend test suite
> **Status:** NOT STARTED
> **Completed steps:** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28

---

## Phase 1 — Foundation (Steps 1–6)

### Step 1: Backend project scaffold
**Status:** COMPLETE
**Files created:**
- `backend/pyproject.toml` — FastAPI, SQLAlchemy, uvicorn, alembic, pydantic, python-jose (JWT), pytest
- `backend/ruff.toml` — enable `N` (pep8-naming) rules per ADR-009
- `backend/alembic.ini` + `backend/alembic/`
- `backend/app/__init__.py`
- `backend/app/main.py` — FastAPI app factory, CORS, lifespan
- `backend/app/config.py` — Pydantic Settings (DATABASE_URL, SECRET_KEY, etc.)
- `backend/app/database.py` — SQLAlchemy engine, sessionmaker, Base

**Depends on:** nothing
**Verify:** `uvicorn app.main:app --reload` starts, `GET /health` returns 200

### Step 2: Frontend project scaffold
**Status:** COMPLETE
**Files created:**
- `frontend/package.json` — react, react-dom, react-router-dom v6, @tanstack/react-query, zustand, axios, tailwindcss, class-variance-authority
- `frontend/vite.config.ts`
- `frontend/tailwind.config.ts` — design tokens (lab color palette, spacing)
- `frontend/postcss.config.js`
- `frontend/tsconfig.json`
- `frontend/.eslintrc.cjs` — `@typescript-eslint/naming-convention` rules per ADR-008
- `frontend/src/main.tsx` — QueryClientProvider, RouterProvider
- `frontend/src/router.tsx` — centralised createBrowserRouter config (ADR-004), React.lazy per route (ADR-007)
- `frontend/src/routes/paths.ts` — typed route path constants
- `frontend/src/lib/query-client.ts` — QueryClient with defaults (staleTime: 60_000) per ADR-006
- `frontend/src/lib/api-client.ts` — Axios instance with base URL
- `frontend/src/stores/auth-store.ts` — Zustand auth store skeleton (ADR-003)
- `frontend/src/stores/notification-store.ts` — Zustand notification store
- `frontend/src/components/PageSkeleton.tsx` — Suspense fallback (ADR-007)
- `frontend/src/components/ProtectedRoute.tsx` — auth guard wrapper (ADR-004)
- `frontend/src/components/AppLayout.tsx` — shell layout (sidebar, header)
- `frontend/src/pages/Dashboard.tsx` — placeholder
- `frontend/src/styles/index.css` — Tailwind @layer directives

**Depends on:** nothing (parallel with Step 1)
**Verify:** `npm run dev` starts, renders AppLayout with sidebar

### Step 3: Core backend domain models
**Status:** COMPLETE
**Files created:**
- `backend/app/domain/__init__.py`
- `backend/app/domain/plate_template.py` — PlateTemplate (id, name, format_type, row_count, column_count, well_naming_scheme, volume_limits, metadata)
- `backend/app/domain/plate_instance.py` — PlateInstance (id, template_id, barcode, plate_role enum, loaded_position, current_state)
- `backend/app/domain/well.py` — Well (plate_instance_id, well_id, row, column, contents, volumes, status, flags)
- `backend/app/domain/device.py` — Device (id, name, model, firmware_version, status enum, calibration_status, supported_plate_formats, volume_range, last_heartbeat)
- `backend/app/domain/enums.py` — shared enums (PlateRole, WellStatus, DeviceStatus, WellFlag)
- `backend/app/persistence/__init__.py`
- `backend/app/persistence/models.py` — SQLAlchemy ORM models mirroring domain
- `backend/app/persistence/repositories/__init__.py`
- `backend/app/persistence/repositories/plate_template_repository.py`
- Alembic initial migration

**Depends on:** Step 1
**Verify:** migration runs, tables created in SQLite, `pytest` domain model unit tests pass

### Step 4: Plate Template CRUD — full vertical slice
**Status:** COMPLETE
**Backend files:**
- `backend/app/api/__init__.py`
- `backend/app/api/plate_templates.py` — CRUD endpoints (GET list, GET by id, POST, PUT, DELETE)
- `backend/app/services/__init__.py`
- `backend/app/services/plate_template_service.py` — business logic layer
- `backend/app/api/schemas/plate_template.py` — Pydantic request/response schemas

**Frontend files:**
- `frontend/src/pages/PlateTemplateManager.tsx` — list + create/edit form
- `frontend/src/api/plate-templates.ts` — TanStack Query hooks (useQuery, useMutation) wrapping Axios (ADR-006)
- `frontend/src/types/plate-template.ts` — TypeScript types

**Depends on:** Steps 1, 2, 3
**Verify:** Create a 96-well template via UI → appears in list → edit → delete. TanStack Query devtools show cache.

### Step 5: Plate coordinate utilities
**Status:** COMPLETE
**Files created:**
- `backend/app/domain/coordinates.py` — row_to_letter(), letter_to_row(), well_id_to_coords(), coords_to_well_id(), is_valid_well(), generate_well_grid(), WELL_FORMATS constant
- `backend/tests/test_coordinates.py` — exhaustive unit tests for 96-well (A1–H12) and 384-well (A1–P24), edge cases

**Frontend files:**
- `frontend/src/lib/plate-coordinates.ts` — mirror of coordinate utilities for client-side grid rendering
- `frontend/src/lib/__tests__/plate-coordinates.test.ts`

**Depends on:** Steps 1, 2
**Verify:** `pytest tests/test_coordinates.py` — all well IDs valid, out-of-bounds rejected, round-trip conversions

### Step 6: Device model + DeviceProtocol + SimulatedDevice
**Status:** COMPLETE
**Files created:**
- `backend/app/device/__init__.py`
- `backend/app/device/protocol.py` — `DeviceProtocol` (typing.Protocol) with methods: connect(), disconnect(), aspirate(), dispense(), move_to_well(), get_status(), is_connected() (ADR-009 naming)
- `backend/app/device/simulated_device.py` — `SimulatedDevice` implementation with configurable delays and error injection
- `backend/app/device/factory.py` — `create_device()` factory function (pattern from ADR-001/011)
- `backend/app/persistence/repositories/device_repository.py`
- `backend/app/api/devices.py` — GET list, GET by id, POST register, PUT update
- `backend/app/api/schemas/device.py`
- `backend/tests/test_simulated_device.py`

**Depends on:** Steps 1, 3
**Verify:** Register device via API, SimulatedDevice.connect() succeeds, aspirate/dispense cycle completes in test

---

## Phase 2 — Protocol & Transfer (Steps 7–11)

### Step 7: Protocol domain model + CRUD API
**Status:** COMPLETE
**Files created:**
- `backend/app/domain/protocol.py` — Protocol (id, name, version, description, supported_plate_formats, liquid_classes, validation_rules, step_definitions JSON, approval_state enum)
- `backend/app/domain/enums.py` — add ApprovalState enum (Draft, PendingReview, Approved, Rejected, Archived)
- `backend/app/persistence/repositories/protocol_repository.py`
- `backend/app/services/protocol_service.py` — version management, approval workflow
- `backend/app/api/protocols.py` — CRUD + approval endpoints
- `backend/app/api/schemas/protocol.py`
- Alembic migration for protocol table

**Depends on:** Step 3
**Verify:** Create protocol, update version increments, approval state transitions enforced

### Step 8: Transfer Step model + transfer plan builder
**Status:** COMPLETE
**Files created:**
- `backend/app/domain/transfer_step.py` — TransferStep (step_number, source_plate, source_well, target_plate, target_well, liquid_type, volumes, speeds, mix, tip_strategy)
- `backend/app/services/transfer_plan_builder.py` — build_transfer_plan() from protocol step definitions, resolve well references
- `backend/app/api/schemas/transfer_step.py`
- `backend/tests/test_transfer_plan_builder.py`

**Depends on:** Steps 5, 7
**Verify:** Build plan from protocol with 96-well source→target, all well references resolve correctly

### Step 9: Protocol Editor UI
**Status:** COMPLETE
**Frontend files:**
- `frontend/src/pages/ProtocolEditor.tsx` — lazy-loaded (ADR-007)
- `frontend/src/components/protocol/StepList.tsx` — ordered step editor
- `frontend/src/components/protocol/TransferRuleBuilder.tsx` — source well → target well mapping UI
- `frontend/src/components/protocol/PlateFormatSelector.tsx`
- `frontend/src/api/protocols.ts` — TanStack Query hooks
- `frontend/src/types/protocol.ts`

**Depends on:** Steps 2, 7
**Verify:** Create protocol with 3 transfer steps, save, reload — data persists

### Step 10: Plate Layout Visualization component
**Status:** COMPLETE
**Frontend files:**
- `frontend/src/components/plate/PlateGrid.tsx` — renders 96 or 384 wells as interactive grid (CSS Grid / Tailwind)
- `frontend/src/components/plate/WellCell.tsx` — individual well with click/hover handlers
- `frontend/src/components/plate/plate-grid.types.ts` — WellData, PlateGridProps types
- `frontend/src/components/plate/__tests__/PlateGrid.test.tsx`
- `frontend/src/pages/PlateLayoutViewer.tsx` — lazy-loaded page wrapping PlateGrid with data

**Depends on:** Steps 2, 5
**Verify:** 96-well grid renders 8×12 cells, 384-well renders 16×24. Wells are clickable. No lag with 384 wells.

### Step 11: Well coloring/highlighting
**Status:** COMPLETE
**Frontend files:**
- `frontend/src/components/plate/well-colors.ts` — color map constants: sample type → color, reagent → color, status → color, validation → color
- `frontend/src/components/plate/WellCell.tsx` — extend with conditional Tailwind classes based on well data
- `frontend/src/components/plate/PlateGridLegend.tsx` — color legend component

**Depends on:** Step 10
**Verify:** Wells show correct colors for different sample types, reagents, statuses. Legend matches.

---

## Phase 3 — Run Setup & Validation (Steps 12–16)

### Step 12: Run model + run setup API
**Status:** COMPLETE
**Files created:**
- `backend/app/domain/run.py` — Run (id, protocol_id, operator, assigned_device, plates, position_mapping, transfer_plan, status enum, timestamps, execution_log, summary_result)
- `backend/app/domain/enums.py` — add RunStatus enum (Idle, Validating, Ready, Running, Paused, Completed, Failed, Cancelled)
- `backend/app/persistence/repositories/run_repository.py`
- `backend/app/services/run_service.py` — create_run(), assign_plates(), get_run()
- `backend/app/api/runs.py` — POST create, GET by id, PUT assign plates, GET list
- `backend/app/api/schemas/run.py`
- Alembic migration

**Depends on:** Steps 7, 6
**Verify:** Create run for a protocol, assign device, assign plates to deck positions

### Step 13: Run Setup UI
**Status:** COMPLETE
**Frontend files:**
- `frontend/src/pages/RunSetup.tsx` — lazy-loaded
- `frontend/src/components/run/DeckPositionMapper.tsx` — drag/assign plates to numbered deck positions
- `frontend/src/components/run/PlateAssignmentPanel.tsx` — select source/target/reagent plates
- `frontend/src/components/run/WellMappingView.tsx` — overlay showing transfer paths on plate grid
- `frontend/src/api/runs.ts` — TanStack Query hooks
- `frontend/src/types/run.ts`

**Depends on:** Steps 10, 12
**Verify:** Select protocol → assign plates → see deck layout → wells highlight mapped transfers

### Step 14: Transfer plan validation engine
**Status:** COMPLETE
**Files created:**
- `backend/app/services/validation/__init__.py`
- `backend/app/services/validation/transfer_validator.py` — validate_transfer_plan() checking: well bounds, plate format compatibility, volume limits (min/max), duplicate target assignments, reserved wells, control well presence, coordinate validity
- `backend/app/services/validation/validation_error.py` — ValidationError with error code, well reference, message (ADR-009 Error suffix)
- `backend/app/api/runs.py` — add POST validate endpoint returning validation results
- `backend/tests/test_transfer_validator.py` — edge case tests per Verification section

**Depends on:** Steps 5, 8, 12
**Verify:** Invalid plans return detailed errors; valid plans pass; edge cases covered (out-of-bounds, duplicate targets, volume violations, missing controls)

### Step 15: Sample/reagent assignment to wells
**Status:** COMPLETE
**Files created:**
- `backend/app/services/well_assignment_service.py` — assign_sample(), assign_reagent(), assign_control(), clear_well()
- `backend/app/api/wells.py` — PUT assign, DELETE clear, GET by plate
- `backend/app/api/schemas/well.py`

**Frontend files:**
- `frontend/src/components/plate/WellAssignmentPanel.tsx` — select well(s) → assign sample/reagent/control
- `frontend/src/api/wells.ts` — TanStack Query mutation hooks

**Depends on:** Steps 10, 3
**Verify:** Click wells on grid → assign sample → well color updates → data persists via API

### Step 16: Import/export plate maps
**Status:** COMPLETE
**Files created:**
- `backend/app/services/plate_map_io.py` — export_plate_map_csv(), export_plate_map_json(), import_plate_map_csv(), import_plate_map_json()
- `backend/app/api/plate_maps.py` — POST import (file upload), GET export (download)
- `backend/tests/test_plate_map_io.py` — round-trip CSV and JSON tests

**Frontend files:**
- `frontend/src/components/plate/ImportExportButtons.tsx` — file picker for import, download trigger for export

**Depends on:** Steps 3, 5, 15
**Verify:** Export 96-well plate → import into new plate instance → wells match. CSV and JSON both work.

---

## Phase 4 — Execution & Monitoring (Steps 17–21)

### Step 17: Run state machine + orchestration engine
**Status:** COMPLETE
**Files created:**
- `backend/app/services/run_state_machine.py` — RunStateMachine class enforcing: Idle→Validating→Ready→Running→Paused→Completed/Failed/Cancelled. Methods: validate(), start(), pause(), resume(), cancel(), complete(), fail(). Invalid transitions raise InvalidTransitionError (ADR-009).
- `backend/app/services/run_orchestrator.py` — orchestrate_run() async function: validates transfer plan, iterates steps, calls DeviceProtocol methods, updates well states, emits events
- `backend/tests/test_run_state_machine.py` — all valid transitions succeed, invalid transitions raise

**Depends on:** Steps 6, 12, 14
**Verify:** State machine rejects Running→Idle. Orchestrator runs full simulation cycle.

### Step 18: WebSocket endpoint + Zustand integration
**Status:** COMPLETE
**Backend files:**
- `backend/app/api/websocket.py` — WebSocket endpoint `/ws/runs/{run_id}` broadcasting run events (step_started, step_completed, well_updated, run_completed, error)
- `backend/app/events/__init__.py`
- `backend/app/events/event_bus.py` — in-process async event bus (publish/subscribe)
- `backend/app/events/run_events.py` — event dataclasses (RunStepEvent, WellUpdateEvent, RunStatusEvent)

**Frontend files:**
- `frontend/src/lib/run-websocket.ts` — WebSocket client, auto-reconnect, parses events, updates Zustand store directly (ADR-003)
- `frontend/src/stores/run-monitor-store.ts` — Zustand store: currentStep, wellStates map, runStatus, errors

**Depends on:** Step 17
**Verify:** Start simulated run → WebSocket delivers events → Zustand store updates within 1s

### Step 19: Live Run Monitor UI
**Status:** COMPLETE
**Frontend files:**
- `frontend/src/pages/LiveRunMonitor.tsx` — lazy-loaded (ADR-007)
- `frontend/src/components/run/RunProgressBar.tsx` — overall progress
- `frontend/src/components/run/LivePlateGrid.tsx` — PlateGrid wired to Zustand run-monitor-store, wells update color in real-time
- `frontend/src/components/run/CurrentStepIndicator.tsx`
- `frontend/src/components/run/RunControlButtons.tsx` — pause/resume/cancel

**Depends on:** Steps 10, 18
**Verify:** Start simulation → wells turn green as completed, red on error, yellow for in-progress. Pause/resume works.

### Step 20: Device simulation execution loop
**Status:** COMPLETE
**Files modified:**
- `backend/app/device/simulated_device.py` — add realistic timing, configurable aspirate/dispense durations, random error injection mode
- `backend/app/services/run_orchestrator.py` — integrate device calls per transfer step: move_to_well → aspirate → move_to_well → dispense, emit events after each

**Depends on:** Steps 6, 17
**Verify:** Full 96-well plate transfer completes in simulation, events emitted per step

### Step 21: Error handling at device/plate/well level
**Status:** COMPLETE
**Files created:**
- `backend/app/domain/errors.py` — DeviceError, TransferError, WellError, CalibrationError, PlateNotFoundError (all with Error suffix per ADR-009)
- `backend/app/services/run_orchestrator.py` — wrap device calls in try/except, log well-level errors, update well status to Failed, emit error events, decide continue-or-abort per protocol rules

**Frontend files:**
- `frontend/src/components/run/ErrorPanel.tsx` — display well-level and device-level errors during/after run
- `frontend/src/components/run/LivePlateGrid.tsx` — failed wells show error tooltip on hover

**Depends on:** Steps 17, 18, 19
**Verify:** Inject error in SimulatedDevice → error appears in UI → well shows failed state → run continues or aborts per config

---

## Phase 5 — Audit, History & Admin (Steps 22–27)

### Step 22: Audit record model + logging middleware
**Status:** COMPLETE
**Files created:**
- `backend/app/domain/audit_record.py` — AuditRecord (actor, action_type enum, target_entity, target_id, timestamp, before_state JSON, after_state JSON, reason)
- `backend/app/persistence/repositories/audit_repository.py`
- `backend/app/services/audit_service.py` — record_audit()
- `backend/app/api/middleware/audit_middleware.py` — FastAPI middleware capturing write operations (POST/PUT/DELETE), auto-recording before/after state
- Alembic migration

**Depends on:** Step 3
**Verify:** Create/update/delete a plate template → audit records created with correct before/after state

### Step 23: Audit Log Viewer UI
**Status:** COMPLETE
**Frontend files:**
- `frontend/src/pages/AuditLogViewer.tsx` — lazy-loaded (ADR-007)
- `frontend/src/components/audit/AuditTable.tsx` — sortable/filterable table
- `frontend/src/components/audit/AuditDetailModal.tsx` — JSON diff view of before/after
- `frontend/src/api/audit.ts` — TanStack Query hooks with pagination

**Depends on:** Steps 2, 22
**Verify:** Perform several actions → audit log shows all with timestamps, actors, diffs

### Step 24: Run History UI
**Status:** COMPLETE
**Frontend files:**
- `frontend/src/pages/RunHistory.tsx` — lazy-loaded (ADR-007)
- `frontend/src/components/run/RunHistoryTable.tsx` — list of past runs with status, protocol, operator, timestamps
- `frontend/src/components/run/RunReviewDetail.tsx` — read-only plate grids showing final well states, execution log
- `frontend/src/api/run-history.ts`

**Depends on:** Steps 10, 12
**Verify:** Completed runs appear in history → drill into run → see final plate state, transfer log

### Step 25: Authentication + RBAC
**Status:** COMPLETE
**Backend files:**
- `backend/app/auth/__init__.py`
- `backend/app/auth/jwt_handler.py` — create_access_token(), decode_token(), role claims
- `backend/app/auth/dependencies.py` — get_current_user() FastAPI dependency, require_role() dependency
- `backend/app/auth/models.py` — User ORM model (id, username, hashed_password, role enum)
- `backend/app/api/auth.py` — POST login, POST register (admin-only)
- `backend/app/api/schemas/auth.py`
- Alembic migration for users table
- Apply `require_role()` to protected endpoints (device management = Admin, protocol approval = Supervisor)

**Frontend files:**
- `frontend/src/stores/auth-store.ts` — flesh out: login(), logout(), token storage, role
- `frontend/src/components/ProtectedRoute.tsx` — check role against required role
- `frontend/src/pages/Login.tsx`

**Depends on:** Steps 1, 2
**Verify:** Login as operator → cannot access device management. Login as admin → can. Invalid token → 401.

### Step 26: Admin/Settings screens
**Status:** COMPLETE
**Frontend files:**
- `frontend/src/pages/DeviceManagement.tsx` — lazy-loaded, admin-protected
- `frontend/src/pages/AdminSettings.tsx` — lazy-loaded, admin-protected
- `frontend/src/components/admin/UserManagement.tsx`
- `frontend/src/components/admin/DeviceRegistration.tsx`
- `frontend/src/api/admin.ts`

**Depends on:** Steps 6, 25
**Verify:** Admin can register devices, manage users. Non-admin sees 403.

### Step 27: Dashboard
**Status:** COMPLETE
**Frontend files:**
- `frontend/src/pages/Dashboard.tsx` — replace placeholder with real content
- `frontend/src/components/dashboard/DeviceStatusCard.tsx`
- `frontend/src/components/dashboard/ActiveRunsPanel.tsx`
- `frontend/src/components/dashboard/RecentAlertsPanel.tsx`
- `frontend/src/api/dashboard.ts` — aggregate queries

**Depends on:** Steps 6, 12, 22
**Verify:** Dashboard shows device statuses, active/recent runs, recent audit alerts

---

## Phase 6 — Polish & Hardening (Steps 28–32)

### Step 28: Structured logging + observability
**Status:** COMPLETE
**Files created/modified:**
- `backend/app/config.py` — added `log_level` setting
- `backend/app/loggingConfig.py` — JSON formatter, request-ID ContextVar, logging setup
- `backend/app/middleware/__init__.py` — middleware package
- `backend/app/middleware/request_id.py` — ASGI middleware for request-ID correlation
- `backend/app/middleware/access_log.py` — ASGI middleware for access logging
- `backend/app/main.py` — wired logging setup and middleware registration
- `backend/app/services/run_orchestrator.py` — structured log calls at step lifecycle
- `backend/app/device/simulated_device.py` — log aspirate/dispense operations
- `backend/app/services/audit_service.py` — log audit record creation

**Depends on:** Steps 17, 22
**Verify:** Run a simulation → structured JSON logs show request_id, operation, well references, durations

### Step 29: Backend test suite
**Status:** NOT STARTED
**Files created:**
- `backend/tests/test_plate_template_service.py`
- `backend/tests/test_protocol_service.py`
- `backend/tests/test_well_assignment.py`
- `backend/tests/test_run_lifecycle.py` — full integration: create protocol → create run → assign plates → validate → execute → verify final state
- `backend/tests/test_audit_middleware.py`
- `backend/tests/test_auth.py`
- `backend/tests/conftest.py` — test DB fixtures, test client

**Depends on:** all backend steps
**Verify:** `pytest --cov` — target >80% coverage on services/ and domain/

### Step 30: Frontend test suite
**Status:** NOT STARTED
**Files created:**
- `frontend/src/components/plate/__tests__/PlateGrid.test.tsx` — renders 96/384, well selection
- `frontend/src/components/plate/__tests__/WellCell.test.tsx` — coloring, click handlers
- `frontend/src/pages/__tests__/PlateTemplateManager.test.tsx` — CRUD flow with MSW mocks
- `frontend/src/pages/__tests__/RunSetup.test.tsx`
- `frontend/vitest.config.ts` or jest config
- `frontend/src/test/setup.ts` — testing-library setup, MSW handlers

Note: Lazy-loaded routes require `act()` wrappers and `await screen.findBy*()` per ADR-007.

**Depends on:** all frontend steps
**Verify:** `npm test` — passes, covers core plate grid and CRUD flows

### Step 31: Performance testing
**Status:** NOT STARTED
**Activities:**
- Render 384-well plate grid — measure render time, ensure <100ms
- Load 50+ plate templates — list renders without lag
- WebSocket: 384 well updates in rapid succession — no dropped frames
- Backend: validate transfer plan with 384×384 transfers — response <500ms

**Depends on:** Steps 10, 14, 18
**Verify:** All targets met on standard dev hardware

### Step 32: Security review
**Status:** NOT STARTED
**Activities:**
- Verify JWT validation on all protected endpoints
- Verify role checks (operator/supervisor/admin) on every write endpoint
- Verify CORS configuration (restrict origins in production)
- Verify SQL injection protection (parameterized queries via SQLAlchemy)
- Verify XSS protection (React handles by default, check dangerouslySetInnerHTML usage = none)
- If Azure: verify DefaultAzureCredential with minimum RBAC roles (ADR-010)
- Verify password hashing (bcrypt/argon2)
- Verify no secrets in source code

**Depends on:** Step 25
**Verify:** Checklist signed off, no OWASP Top 10 violations

---

## Dependency Graph Summary

```
Step 1 (backend scaffold) ──┬── Step 3 (domain models) ──┬── Step 4 (plate CRUD)
                            │                             ├── Step 7 (protocol)
                            │                             ├── Step 12 (run model)
                            │                             ├── Step 15 (well assign)
                            │                             └── Step 22 (audit)
                            ├── Step 5 (coordinates) ─────┬── Step 8 (transfer plan)
                            │                             ├── Step 14 (validation)
                            │                             └── Step 16 (import/export)
                            └── Step 6 (device) ──────────┬── Step 12 (run model)
                                                          ├── Step 17 (state machine)
                                                          └── Step 20 (sim loop)

Step 2 (frontend scaffold) ─┬── Step 4 (plate CRUD UI)
                            ├── Step 9 (protocol editor)
                            ├── Step 10 (plate grid) ─────┬── Step 11 (well colors)
                            │                             ├── Step 13 (run setup UI)
                            │                             ├── Step 15 (well assign UI)
                            │                             ├── Step 19 (live monitor)
                            │                             └── Step 24 (run history)
                            ├── Step 23 (audit UI)
                            ├── Step 25 (auth UI)
                            └── Step 27 (dashboard)

Steps 1+2 are parallel.
Within each phase, backend steps generally precede their frontend counterparts.
```

## Parallelization Opportunities

| Parallel Track A | Parallel Track B |
|---|---|
| Step 1 (backend scaffold) | Step 2 (frontend scaffold) |
| Step 3 (domain models) + Step 5 (coordinates) | Step 10 (plate grid UI) |
| Step 7 (protocol API) | Step 10+11 (plate viz) |
| Step 14 (validation engine) | Step 13 (run setup UI) |
| Step 22 (audit backend) | Step 24 (run history UI) |
| Step 29 (backend tests) | Step 30 (frontend tests) |
