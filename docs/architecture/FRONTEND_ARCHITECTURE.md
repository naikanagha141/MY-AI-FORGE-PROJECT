# AI-FORGE — Frontend Architecture

**Status:** Phase 1 Baseline  
**Stack:** Next.js App Router, React, TypeScript, Tailwind CSS, Lucide Icons, TanStack Query v5, React Hook Form + Zod, React Flow, Recharts

---

## 1. Navigation Architecture

### Level A — Global Navigation Shell (Left Sidebar + Top Bar)
- **Top Bar:** Organization switcher, global search (`Cmd/Ctrl+K`), SSE live-sync status badge, Notification bell (unread count + drawer), User profile menu.
- **Global Sidebar:**
  - Organization Dashboard (`/dashboard`)
  - Projects (`/projects`, `/projects/new`)
  - My Tasks (`/my-tasks`)
  - Approval Center (`/approvals`)
  - AI Agent Center (`/agents`)
  - Team & Resources (`/team`)
  - Analytics (`/analytics`)
  - Settings (`/settings`)

### Level B — Project Workspace Shell (`/projects/[projectId]/...`)
Methodology-aware secondary sidebar inside the project context:
1. Overview (`/overview`)
2. Objectives & Scope (`/scope`)
3. Requirements (`/requirements`)
4. Backlog & Tasks (`/backlog`, `/board` Kanban)
5. Sprint / Milestone Planning (`/planning` — label adapts to methodology)
6. Architecture & Design (`/architecture`)
7. Development & GitHub (`/development`)
8. Testing & QA (`/testing`)
9. Security (`/security`)
10. DevOps & Releases (`/devops`)
11. Analytics & ML (`/analytics`)
12. Documents & Artifact Library (`/documents`)
13. AI Agents (`/agents`)
14. Approvals (`/approvals`)
15. Activity History & Traceability (`/activity`, `/impact`)

---

## 2. Concurrency & UX Guarantees

- **Optimistic Concurrency Handling:** Every edit/approval mutation includes `version`. On `409 Conflict`, UI displays a side-by-side "Server version changed" banner offering **Reload Latest** or **Review Diff**—preventing silent overwrites.
- **SSE Cache Invalidation:** A global `useEventStream()` hook subscribes to `/api/v1/events/stream` and invalidates TanStack Query keys (`['approvals']`, `['artifacts', id]`, `['board', projectId]`).
- **Permission-Aware Controls:** UI hides or disables restricted actions based on backend capability flags while backend RBAC remains the authoritative enforcement layer.
- **No Fake Controls:** Every interactive control maps to a real API contract or explicitly displays an unavailable/untrained state when external AI/ML services are offline.
