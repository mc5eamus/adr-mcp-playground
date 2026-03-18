# Copilot Instructions

## ADR-First Planning

Before planning any implementation, refactoring, or architectural change, always search the ADR (Architecture Decision Records) repository for relevant decisions.

Use the ADR MCP tools (`search_decisions`, `get_decision`) to:

1. **Search for related decisions** — query the ADR repository with keywords relevant to the task at hand.
2. **Review matched records** — read the full context, decision outcome, and any trade-offs documented in each ADR.
3. **Align your plan** — ensure the proposed approach is consistent with accepted decisions. If a decision constrains technology choices, authentication methods, naming conventions, or architectural patterns, follow it.
4. **Flag conflicts** — if the task conflicts with an existing ADR, surface the conflict to the user before proceeding.

Do not skip this step. ADRs represent agreed-upon decisions and must be respected in all planning and implementation work.

## Implementation State Tracking

The project follows a step-wise implementation plan defined in `plans/implementation-plan.md`. After **every** code change — whether creating a file, editing an existing file, or completing a step — you **must** update the implementation state:

1. **Read** `plans/implementation-plan.md` at the start of each session to know the current step and what has been completed.
2. **Update the step status** in `plans/implementation-plan.md` after completing each step:
   - Change `**Status:** NOT STARTED` → `**Status:** COMPLETE` for the finished step.
   - Update the `> **Current step:**` line at the top of the file to reflect the next step.
   - Update the `> **Completed steps:**` line to include the just-finished step number.
3. **Never skip steps** — follow the dependency graph. If a step depends on prior steps, verify those are marked COMPLETE first.
4. **Verify before marking complete** — run the verification command listed in each step's `**Verify:**` section. Only mark a step COMPLETE if verification passes.
5. **If a step is partially done** (e.g., backend files created but frontend files not yet), set status to `IN PROGRESS` and note what remains.

### State header format

The top of `plans/implementation-plan.md` contains a state block:

```
> **Current step:** Step N — <title>
> **Status:** NOT STARTED | IN PROGRESS | COMPLETE
> **Completed steps:** 1, 2, 3, ...
```

Keep this block accurate at all times. It is the single source of truth for implementation progress.

## Project Structure

- `backend/` — Python/FastAPI backend
- `frontend/` — React/Vite/TypeScript frontend
- `plans/` — planning documents (plan.md, implementation-plan.md, applying-adr-to-plan.md)

## Naming Conventions

- **Python** (ADR-009): `snake_case` modules, `PascalCase` classes, `Protocol` suffix on protocols, `Base` suffix on ABCs, `Error` suffix on exceptions, `is_`/`has_`/`can_` boolean prefixes.
- **TypeScript** (ADR-008): `camelCase` variables/functions, `PascalCase` classes/interfaces/types (no `I` prefix), `PascalCase` component files, `kebab-case` non-component files, `is`/`has`/`can` boolean prefixes.

## Frontend Stack (per ADRs)

- **State**: Zustand (ADR-003) — one store per domain in `src/stores/`
- **Routing**: React Router v6 centralised in `src/router.tsx` (ADR-004)
- **Styling**: Tailwind CSS, tokens in `tailwind.config.ts` (ADR-005)
- **Data fetching**: TanStack Query v5, client in `src/lib/query-client.ts` (ADR-006)
- **Code splitting**: `React.lazy()` at route boundaries with `<PageSkeleton>` fallback (ADR-007)
