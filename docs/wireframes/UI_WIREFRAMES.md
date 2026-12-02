# AI-FORGE — Complete UI/UX Wireframes (Level A & Level B)

**Status:** Phase 1 Baseline  
**Coverage:** All 26 required Global & Project Workspace screens, primary interactions, and navigation flows.

---

## 1. Authentication Screens (Login, Registration, Password Recovery)

```text
+-----------------------------------------------------------------------+
|  [AI-FORGE Logo]                                                      |
|                                                                       |
|           +-----------------------------------------------+           |
|           |  Sign In to AI-FORGE                          |           |
|           |  Email:    [ anagha@org.com                 ] |           |
|           |  Password: [ •••••••••••••••                ] |           |
|           |  [x] Remember device   [Forgot password?]     |           |
|           |  [           Sign In (Primary)              ] |           |
|           |  -------------------------------------------  |           |
|           |  New team? [Create Account / Register]        |           |
|           +-----------------------------------------------+           |
+-----------------------------------------------------------------------+
```
*Interactions:* Zod validation -> `POST /api/v1/auth/login` -> redirect to `/dashboard`. Registration collects Name, Email, Password (Argon2id), Organization Name/Invite Code. Password recovery requests signed email token.

---

## 2. Global Level A Screens

### 2.1 Organization Dashboard (`/dashboard`)
```text
+-----------------------------------------------------------------------------------+
| AI-FORGE | [Org: Acme Eng v] | [Search projects, artifacts... Ctrl+K] | [Bell 3] [U]|
+------------+----------------------------------------------------------------------+
| Dashboard  | KPI Row: [Total: 12] [Active: 8] [Completed: 2] [Delayed: 1] [Risk:1]|
| Projects   +-----------------------------------+----------------------------------+
| My Tasks   | Project Health & Timelines        | Pending Approvals (4)            |
| Approvals  | - Bookstore Mgmt [Agile] [OnTrack]| - [REQ-04] Return 7->14d [Review]|
| AI Agents  | - Billing Core   [V-Model][AtRisk]| - [ARCH-02] Payment ADR  [Review]|
| Team       +-----------------------------------+----------------------------------+
| Analytics  | Team Capacity & Workload Chart    | Recent AI Agent & Team Activity  |
| Settings   | [Recharts Bar: Dev/QA/Design load]| - ReqAgent proposed 4 stories    |
+------------+-----------------------------------+----------------------------------+
```

### 2.2 Project Listing (`/projects`) & Project Creation (`/projects/new`)
- **Project Listing:** Filterable/sortable table & cards (Methodology badge, Health pill, Lead PM, Progress %, Open Risks, Pending Approvals).
- **Project Creation Wizard (3 Steps):**
  1. Basics (Name, Key e.g. `BMS`, Objectives & Scope)
  2. Methodology Selection (`Agile/Scrum`, `Waterfall`, `Iterative`, `Incremental`, `V-Model`, `Spiral`, `Hybrid`) + preview of generated workflow stages & approval gates
  3. Team & Role Assignment -> `POST /api/v1/projects` creates workspace + workflow stages atomically.

### 2.3 Global My Tasks, Approval Center, AI Agent Center, Team, Analytics, Notifications, Settings
- **My Tasks (`/my-tasks`):** Cross-project assigned tasks sorted by priority/due date with quick status transitions.
- **Approval Center (`/approvals`):** Split-pane inbox: left list of `PENDING` proposals (agent/human author, model tag, risk badge); right pane shows **Old vs. Proposed Diff**, **Affected Downstream Artifacts**, **Evidence/Rationale**, and `[Approve]` / `[Edit & Approve]` / `[Request Revision]` / `[Reject]` actions (with OCC `version`).
- **AI Agent Center (`/agents`):** Status of all 9 specialist agents, active Taskiq job queue, Model Router health (`OpenAI`, `Ollama`, `Custom LLM`), token/latency logs.
- **Team & Resources (`/team`):** Org members, roles, capacity hours, project allocations.
- **Analytics (`/analytics`):** Org-wide velocity, test coverage, defect trend, agent acceptance rate, ML model comparisons (shows real measured metrics or "Insufficient Data").
- **Notifications Drawer & Page (`/notifications`):** Unread/all filter, click navigates directly to artifact/approval/stage; zero secrets displayed.
- **Settings (`/settings`):** Profile, password/MFA, Org RBAC policies, Model Router config (admin only, masked API keys), GitHub App installation.

---

## 3. Project Workspace Screens (Level B — `/projects/[id]/...`)

```text
+-----------------------------------------------------------------------------------+
| <- Back to Org | Project: Bookstore Management System [Agile/Scrum] [Health: Good]|
+----------------+------------------------------------------------------------------+
| Overview       | [Phase Handoff Bar]                                              |
| Scope          | [Req: Approved] -> [Arch: Active] -> [Dev: Ready] -> [QA: Locked]|
| Requirements   +------------------------------------------------------------------+
| Backlog/Tasks  | (Active Workspace Screen Content Area)                           |
| Kanban Board   |                                                                  |
| Sprint Plan    |  - Methodology-adaptive tabs & controls                          |
| Arch & Design  |  - Role-based Edit vs Read-Only Approved Baseline indicators      |
| Dev & GitHub   |  - "Ask Specialist Agent" contextual action button               |
| Testing & QA   |                                                                  |
| Security       |                                                                  |
| DevOps/Release |                                                                  |
| Analytics & ML |                                                                  |
| Documents/Lib  |                                                                  |
| AI Agents      |                                                                  |
| Approvals      |                                                                  |
| Activity/Impact|                                                                  |
+----------------+------------------------------------------------------------------+
```

### Key Project Screen Layouts & Interactions
1. **Project Overview & Workflow Readiness (`/overview`):** Phase readiness checklist (entry criteria met/unmet), active blockers, ML Risk/Effort summary, quick jump to pending gates.
2. **Objectives & Scope (`/scope`):** Versioned Business Objectives, In-Scope / Out-of-Scope lists, `[Propose Revision]` button for approved baseline.
3. **Requirements (`/requirements`):** Tree/table of Business, Functional, NFR items; `[Run Requirements Agent]` -> generates ambiguity report & user story proposals into Approvals.
4. **User Stories & Backlog (`/backlog`):** Epic-grouped stories with Acceptance Criteria, Story Points, ML Effort Estimate badge, priority drag/reorder.
5. **Tasks & Kanban Board (`/board`):** Columns synced to project workflow (`To Do`, `In Progress`, `In Review`, `QA`, `Done`), WIP limits, SSE live updates, `409` conflict toast on concurrent drag.
6. **Sprint / Milestone Planning (`/planning`):** Adapts to methodology (Sprints & velocity for Agile; sequential Phase Gates & milestones for Waterfall/V-Model).
7. **Architecture & Design (`/architecture`):** ADRs, Mermaid/React Flow component diagrams, DB schema specs, API endpoint specs, UI/UX wireframe uploads. Designers edit UI drafts; Developers view approved specs read-only.
8. **Development & GitHub (`/development`):** Linked repo, branches, commits, PR statuses, CI checks, task-to-PR links, `[Run Coding Agent]` proposal drawer.
9. **Testing & QA (`/testing`):** Test Plans, Test Cases linked to Requirements, Execution pass/fail logs, Defect tracker, `[Run Testing Agent]`.
10. **Security (`/security`):** Vulnerability findings (severity, status, linked PR/file), dependency & secret scan results, security gate sign-off.
11. **DevOps & Releases (`/devops`):** Docker/CI configs, Release checklists, Deployment logs, Rollback plans, `[Approve Release Gate]` (restricted to authorized roles).
12. **Analytics & ML (`/analytics`):** Project burndown/health charts + **Effort / Risk / Defect ML predictions** + Model Comparison (Custom LLM vs GPT vs Ollama). Displays explicit `"Model not trained / Insufficient project data"` state when data is absent.
13. **Shared Artifact Library & Documents (`/documents`):** Unified searchable library of all approved & draft artifacts across teams, upload docs for RAG ingestion (shows chunk/index status).
14. **Version History & Diff Modal (`/artifacts/[id]/versions`):** Timeline of `v1 -> v2 -> v3`, unified/side-by-side diff between `APPROVED` and `PENDING_APPROVAL` revision, reviewer comments.
15. **Project AI Agents & Approvals (`/agents`, `/approvals`):** Scoped to project runs and project approval gates.
16. **Activity Timeline & Change Impact Visualization (`/activity`, `/impact`):**
    - **Activity Timeline:** Chronological immutable feed of creations, reviews, approvals, rejections, handoffs.
    - **Change Impact Visualization (React Flow):** Interactive traceability graph (`Requirement -> Epic -> Story -> Task -> Arch -> Code -> Test -> Defect -> Release`). Selecting any node (e.g., *Bookstore Return Policy 7d -> 14d*) highlights impacted downstream nodes, shows confidence/evidence, and lists one-click `[Draft Impact Proposals]` routed to Approval Center.
