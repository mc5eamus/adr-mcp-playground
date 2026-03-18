# Plan: Laboratory Liquid Dispenser Control Plane

## TL;DR

Build a 2-tier lab control plane for managing a liquid dispenser in a PCR lab. Python (FastAPI) backend serves as source of truth for plates, wells, protocols, runs, and audit data. React/Vite/TypeScript frontend provides plate-centric visualization, protocol editing, run monitoring, and administrative tools. A device abstraction layer supports both simulated and real dispensers.

---

## Architecture Overview

- **Frontend**: React + Vite + TypeScript — desktop-oriented lab UI
  - State management: Zustand for global client-side state *(ADR-003 — Use Zustand for Global Client-Side State Management)*
  - Routing: React Router v6 with centralised route configuration *(ADR-004 — Adopt React Router v6 with Centralised Route Configuration)*
  - Styling: Tailwind CSS with design tokens in `tailwind.config.ts` *(ADR-005 — Use Tailwind CSS as the Primary Styling Strategy)*
  - Data fetching: TanStack Query v5 for server-state caching and deduplication *(ADR-006 — Use TanStack Query for Server-State Data Fetching)*
  - Code splitting: `React.lazy()` at route boundaries with `<Suspense>` fallbacks *(ADR-007 — Apply Route-Level Code Splitting via React.lazy and Suspense)*
- **Backend**: Python + FastAPI — REST APIs, WebSocket real-time updates, domain logic, persistence
- **Device Layer**: Abstraction over real or simulated liquid dispensers
- **Database**: SQLite (dev) / PostgreSQL (prod) via SQLAlchemy or equivalent ORM
- **Real-time**: WebSockets for live run monitoring

---

## Core Domain Model

### Device
- id, name, model, firmware_version, status, connectivity_state
- calibration_status, supported_plate_formats, supported_volume_range, last_heartbeat

### Plate Template
- id, name, format_type, row_count, column_count, well_naming_scheme
- supported_volume_limits_per_well, metadata (shape, intended use)

### Plate Instance
- id, template_id, barcode/label, plate_role (source/target/reagent/waste/control)
- loaded_position, current_state

### Well
- plate_instance_id, well_id, row, column, contents
- assigned_sample_or_reagent, expected_volume, current_volume, status
- flags (reserved, invalid, completed, contaminated_risk)

### Protocol
- id, name, version, description, supported_plate_formats
- liquid_classes, validation_rules, step_definitions, approval_state

### Transfer Step
- step_number, source_plate, source_well, target_plate, target_well
- liquid_type, requested_volume, aspirate_speed, dispense_speed
- mix_before_or_after, tip_strategy, sequencing_constraints

### Run
- id, protocol_id, operator, assigned_device
- source_plates, target_plates, plate_to_position_mapping
- transfer_plan, status, timestamps, execution_log, summary_result

### Audit Record
- actor, action_type, target_entity, timestamp
- before_state, after_state, reason_or_comment

---

## Plate- and Well-Centric Workflow

1. **Define protocol with plate awareness** — specify allowed source/target plate types, valid well coordinates, transfer constraints, min/max volumes, control well rules
2. **Assign physical plates to run** — operator assigns plate instances to device deck positions; system validates format compatibility
3. **Map contents to wells** — assign samples, reagents, controls to source wells; map expected outputs to target wells
4. **Validate transfer plan** — backend validates all well references, plate compatibility, volume limits, duplicate targets, reserved wells, control well presence, coordinate bounds
5. **Execute with live plate progress** — frontend shows current plate/well, completed/failed/skipped wells, progress by plate and step
6. **Review final plate state** — inspect well outcomes, final occupancy, deviations, audit trail

---

## User Roles

| Role | Capabilities |
|------|-------------|
| **Lab Operator** | Prepare runs, assign plates/wells, start/monitor execution, respond to warnings |
| **Lab Supervisor** | Review/approve protocols, check traceability/run history, investigate errors |
| **Administrator** | Manage devices, configure plate templates/integrations, review diagnostics |

---

## Functional Requirements

| ID | Requirement |
|----|-------------|
| FR-1 | Plate template management — define, view, manage labware formats |
| FR-2 | Plate instance registration — create/register physical plates with barcode, role, template, position |
| FR-3 | Well-aware protocol definition — create/edit protocols referencing source/target plates, wells, transfer rules |
| FR-4 | Plate layout visualization — interactive well grids for inspecting and reviewing assignments |
| FR-5 | Sample and reagent assignment — assign to specific wells or reservoir positions |
| FR-6 | Source-to-target transfer mapping — define transfers from source well to one or more target wells |
| FR-7 | Plate and well validation — validate all references before execution |
| FR-8 | Run setup with labware mapping — assign labware to device positions, confirm format match |
| FR-9 | Run execution — start, pause, resume, cancel with backend orchestration |
| FR-10 | Live run monitoring — real-time well-level progress via WebSocket |
| FR-11 | Error handling at plate/well level — record and present device/plate/well-level errors |
| FR-12 | Audit trail — record protocol changes, plate assignments, well mappings, run actions |
| FR-13 | Run history and replayability — store and review completed run data |
| FR-14 | Device simulation mode — test plate loading, transfers, errors without hardware |
| FR-15 | Import/export plate maps — CSV or JSON for integration with upstream workflows |

---

## Non-Functional Requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | Safety & correctness — prevent execution when plates/wells/transfers are invalid |
| NFR-2 | Backend as source of truth — all validation enforced server-side |
| NFR-3 | Reliability — durable persistence of protocols, plate maps, runs, audit records |
| NFR-4 | Real-time responsiveness — UI reflects state changes within ~1 second |
| NFR-5 | Usability — clear plate/well visualizations for operators |
| NFR-6 | Traceability — traceable records of all assignments, actions, and transfers |
| NFR-7 | Extensibility — support new labware formats without major redesign |
| NFR-8 | Testability — automated tests for validation, plate mapping, well coordinates, simulation |
| NFR-9 | Maintainability — modular separation of device control, plate logic, protocol rules, UI |
| NFR-10 | Performance — interactive 96/384-well layouts without noticeable lag |
| NFR-11 | Security — authenticated access, role-based permissions |
| NFR-12 | Observability — structured logs for device communication, transfer execution, validation failures |

---

## Frontend Screens

All routes are defined in a single centralised `src/router.tsx` configuration using `createBrowserRouter` *(ADR-004 — Adopt React Router v6 with Centralised Route Configuration)*. Each route component is lazy-loaded via `React.lazy()` with a `<PageSkeleton>` Suspense fallback *(ADR-007 — Apply Route-Level Code Splitting via React.lazy and Suspense)*. Auth-guarded routes use a shared `<ProtectedRoute>` wrapper *(ADR-004)*. Route paths are exported as typed constants from `src/routes/paths.ts`.

1. **Dashboard** — device status, recent/active runs, alerts
2. **Plate Template Manager** — CRUD for labware definitions
3. **Protocol Editor** — plate-aware step editing with transfer rule builder
4. **Plate Layout Viewer** — 96/384-well grid views with color coding by sample type, reagent, status, validation
5. **Run Setup** — assign source/target/reagent plates to deck positions, map wells, validate
6. **Live Run Monitor** — real-time plate progress, current well transfer, completed/failed/skipped indicators
7. **Run History** — browse past runs, inspect plate mappings and outcomes
8. **Audit Log Viewer** — searchable audit trail
9. **Device Management** — register/configure devices, view diagnostics *(protected: Administrator role)*
10. **Admin / Settings** — user management, roles, system configuration *(protected: Administrator role)*

---

## Backend Structure (Python / FastAPI)

All Python module, package, class, function, and variable names follow the conventions established in *(ADR-009 — Establish Naming Conventions for Python Code)*. Key rules: modules use `snake_case`, classes use `PascalCase`, protocols use `Protocol` suffix, abstract base classes use `Base` suffix, exceptions use `Error` suffix, and boolean-returning functions use `is_`/`has_`/`can_` prefixes.

### Modules
- `api/` — REST route handlers and WebSocket endpoints
- `domain/` — core domain models (plates, wells, protocols, runs, transfers)
- `services/` — business logic (validation, orchestration, audit)
- `device/` — device abstraction layer (protocol + simulator + future hardware adapters)
- `persistence/` — database models, repositories, migrations
- `auth/` — authentication and role-based access control
- `events/` — event bus for real-time updates and audit logging

### Key Backend Patterns
- Device abstraction: `DeviceProtocol` (using `typing.Protocol`) with `SimulatedDevice` implementation *(ADR-009 — Protocol suffix convention)*. Factory function selects implementation at runtime, following the pattern established in *(ADR-001 — Use Qdrant as the Vector Store for ADR Semantic Search)* and *(ADR-011 — Add Azure AI Search as an Alternative Vector Store Backend)*
- Plate coordinate utilities: row/column to well ID conversion, bounds checking
- Transfer plan validator: checks all FR-7 rules before run can start
- Run state machine: Idle → Validating → Ready → Running → Paused → Completed/Failed/Cancelled
- Audit middleware: captures state changes automatically

---

## Implementation Phases

### Phase 1 — Foundation
1. Initialize backend project (FastAPI, SQLAlchemy, SQLite, project structure). Configure Ruff with `pep8-naming` rules *(ADR-009)*
2. Initialize frontend project (React + Vite + TypeScript). Set up centralised route config with `createBrowserRouter` *(ADR-004)*, Tailwind CSS *(ADR-005)*, Zustand stores *(ADR-003)*, TanStack Query client *(ADR-006)*, ESLint naming rules *(ADR-008)*
3. Implement core domain models (Plate Template, Plate Instance, Well, Device)
4. Implement plate template CRUD API and frontend screen. Use TanStack Query for data fetching *(ADR-006)*
5. Implement plate coordinate utilities and well grid generation
6. Implement device model and `DeviceProtocol` with `SimulatedDevice` *(ADR-009 — Protocol suffix)*

### Phase 2 — Protocol & Transfer
7. Implement Protocol domain model and CRUD API
8. Implement Transfer Step model and transfer plan builder
9. Build protocol editor UI with plate-aware step definition. Lazy-load via `React.lazy()` *(ADR-007)*
10. Build plate layout visualization component (96-well and 384-well grids). Style with Tailwind utility classes *(ADR-005)*
11. Implement well coloring/highlighting by type, status, assignment

### Phase 3 — Run Setup & Validation
12. Implement Run model and run setup API
13. Build run setup UI — plate assignment, deck position mapping, well mapping
14. Implement transfer plan validation engine (FR-7 rules)
15. Implement sample/reagent assignment to wells (FR-5)
16. Build import/export for plate maps (CSV/JSON) (FR-15)

### Phase 4 — Execution & Monitoring
17. Implement run state machine and orchestration engine
18. Implement WebSocket endpoint for live run updates. Frontend WebSocket handler updates Zustand store directly *(ADR-003)*
19. Build live run monitoring screen with real-time well progress. Lazy-loaded route *(ADR-007)*
20. Implement device simulation execution loop via `DeviceProtocol` *(ADR-009)*
21. Implement error handling at device/plate/well level (FR-11). Exception classes use `Error` suffix *(ADR-009)*

### Phase 5 — Audit, History & Admin
22. Implement audit record model and logging middleware (FR-12)
23. Build audit log viewer UI. Lazy-loaded route *(ADR-007)*
24. Build run history and review screen (FR-13). Lazy-loaded route *(ADR-007)*
25. Implement authentication and role-based access control (NFR-11). Frontend uses `<ProtectedRoute>` wrapper *(ADR-004)*. If using Azure services, authenticate via `DefaultAzureCredential` *(ADR-010)*
26. Build admin/settings screens (device management, user management). Lazy-loaded routes *(ADR-007)*
27. Implement dashboard with status overview

### Phase 6 — Polish & Hardening
28. Add structured logging and observability (NFR-12)
29. Add comprehensive backend tests (validation, plate mapping, simulation)
30. Add frontend tests (component tests for plate grid, integration tests). Lazy-loaded routes require `act()` wrappers and `await screen.findBy*()` *(ADR-007)*
31. Performance testing with 384-well plate operations
32. Security review and hardening. Verify all Azure service auth uses `DefaultAzureCredential` with minimum RBAC roles *(ADR-010)*

---

## Verification

1. **Unit tests**: plate coordinate utilities, transfer plan validation, well bounds checking, run state machine transitions
2. **Integration tests**: full run lifecycle through API — create protocol → assign plates → validate → execute → review
3. **Frontend component tests**: plate grid renders correctly for 96-well and 384-well formats, well selection/highlighting works
4. **Simulation smoke test**: complete dispensing run in simulation mode end-to-end
5. **Validation edge cases**: out-of-bounds wells, mismatched plate formats, volume limit violations, duplicate target assignments, missing controls
6. **WebSocket test**: live updates arrive within 1 second of backend state change
7. **Audit verification**: all write operations produce audit records with correct before/after state
8. **Role-based access test**: operators cannot approve protocols, non-admins cannot manage devices

---

## Decisions

- **Database**: Start with SQLite for development simplicity; structure for PostgreSQL migration. If production uses Azure Database for PostgreSQL, authenticate via `DefaultAzureCredential` — no connection string passwords *(ADR-010 — Use Default Azure Credentials Over Keys for All Azure Services)*
- **Device abstraction**: Protocol-based pattern (`DeviceProtocol` per `typing.Protocol`) with `SimulatedDevice` as default; real adapters added later. Naming follows *(ADR-009 — Establish Naming Conventions for Python Code)* — `Protocol` suffix for structural interfaces, `Base` suffix for abstract base classes
- **Real-time**: WebSockets over SSE for bidirectional communication potential. Zustand stores are accessible from WebSocket handlers outside React components *(ADR-003 — Use Zustand for Global Client-Side State Management)*
- **Auth**: JWT-based authentication with role claims; session management in backend. Frontend route guards via `<ProtectedRoute>` wrapper *(ADR-004 — Adopt React Router v6 with Centralised Route Configuration)*
- **Plate coordinates**: Use standard alphanumeric naming (A01-P24); support both 96-well (A-H, 1-12) and 384-well (A-P, 1-24)
- **Frontend state**: Zustand for global client-side state (auth, notifications, UI preferences) *(ADR-003 — Use Zustand for Global Client-Side State Management)*; TanStack Query v5 for all server-state data fetching *(ADR-006 — Use TanStack Query for Server-State Data Fetching)*. Server state and client state are explicitly separated per these ADRs
- **Frontend styling**: Tailwind CSS with design tokens in `tailwind.config.ts`; utility classes for all new components, `cva` for components exceeding ~8 classes *(ADR-005 — Use Tailwind CSS as the Primary Styling Strategy)*
- **Frontend naming**: TypeScript naming conventions enforced via `@typescript-eslint/naming-convention` — no `I` prefix on interfaces, `PascalCase` component files, `kebab-case` non-component files, `is_`/`has_`/`can_` boolean prefixes *(ADR-008 — Establish Naming Conventions for TypeScript Code)*
- **Monorepo layout**: `backend/` and `frontend/` directories in the same workspace

---

## Scope Boundaries

**Included:**
- Full CRUD for plate templates, protocols, plate instances, runs
- Plate-centric visualization (96/384-well grids)
- Transfer plan definition, validation, and simulated execution
- Real-time monitoring via WebSocket
- Audit trail and run history
- Role-based access control
- Device simulation mode
- CSV/JSON import/export of plate maps

**Excluded:**
- Real hardware device drivers (adapter interface provided, implementation deferred)
- LIMS integration (interface points identified but not implemented)
- Barcode scanner integration (barcode field supported, scanner API deferred)
- Multi-device orchestration (single device per run initially)
- Advanced analytics or reporting dashboards
- Mobile-responsive layout (desktop-oriented)
