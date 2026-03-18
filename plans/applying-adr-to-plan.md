# Applying ADRs to the Laboratory Liquid Dispenser Plan

## Context

The plan at `plans/plan.md` describes a 2-tier lab control plane (Python/FastAPI backend, React/Vite/TypeScript frontend) for managing a liquid dispenser in a PCR lab. Before implementation, the plan was validated against the project's Architecture Decision Records (ADR-001 through ADR-011) to ensure compliance with accepted decisions.

## Decision Points Extracted from the Plan

12 key decision points were identified:

1. Frontend framework (React + Vite + TypeScript)
2. Frontend state management
3. Frontend routing
4. Frontend styling
5. Frontend data fetching
6. Frontend code splitting
7. Backend framework (Python + FastAPI)
8. Database (SQLite dev / PostgreSQL prod)
9. Real-time communication (WebSockets)
10. Authentication & RBAC
11. Device abstraction layer naming and pattern
12. Naming conventions (Python and TypeScript)

## ADR Search Results

Each decision point was searched against the ADR repository. The ADR repository covers:

| ADR | Title | Domains |
|-----|-------|---------|
| ADR-001 | Use Qdrant as the Vector Store for ADR Semantic Search | infrastructure, search |
| ADR-002 | Use Azure OpenAI for Embedding Generation | ai, infrastructure |
| ADR-003 | Use Zustand for Global Client-Side State Management | frontend, state-management |
| ADR-004 | Adopt React Router v6 with Centralised Route Configuration | frontend, routing |
| ADR-005 | Use Tailwind CSS as the Primary Styling Strategy | frontend, design-system |
| ADR-006 | Use TanStack Query for Server-State Data Fetching | frontend, data-fetching |
| ADR-007 | Apply Route-Level Code Splitting via React.lazy and Suspense | frontend, performance |
| ADR-008 | Establish Naming Conventions for TypeScript Code | frontend, convention |
| ADR-009 | Establish Naming Conventions for Python Code | api, convention |
| ADR-010 | Use Default Azure Credentials Over Keys for All Azure Services | infrastructure, security |
| ADR-011 | Add Azure AI Search as an Alternative Vector Store Backend | infrastructure, search |

## Compliance Analysis

### Decisions with ADR coverage — found compliant or corrected

| Plan Decision | Relevant ADRs | Status |
|---|---|---|
| React + Vite + TypeScript frontend | ADR-003, 004, 005, 006, 007, 008 | **Compliant** — stack is consistent with the ADR ecosystem |
| State management | ADR-003 | **Corrected** — plan originally said "Context + hooks or Zustand"; resolved to Zustand per ADR-003 |
| Routing | ADR-004 | **Gap filled** — plan did not specify router; now mandates React Router v6 with centralised config |
| Styling | ADR-005 | **Gap filled** — plan did not specify styling approach; now mandates Tailwind CSS |
| Data fetching | ADR-006 | **Gap filled** — plan did not specify data-fetching library; now mandates TanStack Query v5 |
| Code splitting | ADR-007 | **Gap filled** — plan listed 10 screens but did not specify lazy loading; now mandates `React.lazy()` at route boundaries |
| TypeScript naming | ADR-008 | **Gap filled** — plan did not mention TS naming rules; now references ADR-008 conventions |
| Python naming | ADR-009 | **Non-compliance fixed** — plan used `DeviceInterface`; renamed to `DeviceProtocol` per ADR-009 Protocol suffix convention |
| Protocol/abstraction pattern | ADR-001, ADR-011 | **Compliant** — device abstraction follows same factory + protocol pattern as the vector store backends |
| Azure credential policy | ADR-010 | **Gap filled** — plan now notes `DefaultAzureCredential` requirement if deployed to Azure |

### Decisions with no ADR coverage (no conflict)

These plan decisions have no matching ADRs. They are neither compliant nor non-compliant — the ADR repository simply does not govern these areas:

- Backend framework choice (Python + FastAPI)
- Database choice (SQLite / PostgreSQL / SQLAlchemy)
- Real-time communication pattern (WebSockets)
- Authentication & RBAC strategy (JWT + role claims)
- Audit trail design
- Observability / structured logging
- Testing strategy
- Run state machine pattern
- Import/export plate maps (CSV/JSON)

## Non-Compliance Issues Found and Fixed

### 1. `DeviceInterface` → `DeviceProtocol`

- **ADR-009** requires `typing.Protocol` types to use a `Protocol` suffix and `abc.ABC` types to use a `Base` suffix.
- The plan originally named the device abstraction `DeviceInterface`.
- **Fix:** Renamed to `DeviceProtocol` throughout the plan.

### 2. Frontend library stack left unspecified

- ADR-003, 004, 005, 006, and 007 collectively mandate Zustand, React Router v6, Tailwind CSS, TanStack Query, and route-level code splitting.
- The plan's Architecture Overview originally listed only "React + Vite + TypeScript" with no detail on these libraries.
- **Fix:** Expanded the Architecture Overview with all five library decisions and added inline ADR references.

### 3. State management ambiguity

- The plan's Decisions section originally said "React state management (Context + hooks or Zustand)".
- ADR-003 has accepted Zustand as the standard — this is not an open choice.
- **Fix:** Resolved to Zustand; removed Context + hooks as an option.

## Changes Applied to the Plan

All ADR references were added inline throughout these sections:

| Section | ADRs Added |
|---|---|
| Architecture Overview | ADR-003, ADR-004, ADR-005, ADR-006, ADR-007 |
| Frontend Screens | ADR-004, ADR-007 |
| Backend Structure | ADR-001, ADR-009, ADR-011 |
| Decisions | ADR-003, ADR-004, ADR-005, ADR-006, ADR-008, ADR-009, ADR-010 |
| Phase 1 — Foundation | ADR-003, ADR-004, ADR-005, ADR-006, ADR-008, ADR-009 |
| Phase 2 — Protocol & Transfer | ADR-005, ADR-007 |
| Phase 4 — Execution & Monitoring | ADR-003, ADR-007, ADR-009 |
| Phase 5 — Audit, History & Admin | ADR-004, ADR-007, ADR-010 |
| Phase 6 — Polish & Hardening | ADR-007, ADR-010 |
