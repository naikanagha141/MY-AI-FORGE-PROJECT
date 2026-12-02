# AI-FORGE — Functional Specification & RBAC Matrix

**Status:** Phase 1 Baseline

---

## 1. Functional Modules

| Code | Domain | Key Capabilities |
| :--- | :--- | :--- |
| **FR-01** | Auth & Identity | Registration, Argon2id login, JWT access + rotating refresh tokens, password recovery, optional MFA hook, user profile. |
| **FR-02** | Organization & Membership | Multi-tenant org creation, member invitations, org-level roles, capacity/workload metadata. |
| **FR-03** | Project Management | Project creation with methodology selection, objectives & scope, team assignment, project health status. |
| **FR-04** | Adaptive Workflow Engine | Reusable methodology templates; per-project phases, stages, dependencies, entry/exit criteria, approval gates, conditional transitions. |
| **FR-05** | Requirements & Planning | Business/Functional/Non-Functional requirements, Epics, User Stories, Acceptance Criteria, Tasks, Subtasks, Dependencies, Sprints, Kanban board, Backlog. |
| **FR-06** | Shared Artifact & Version Engine | Unified artifact registry (`DRAFT -> SUBMITTED_FOR_REVIEW -> PENDING_APPROVAL -> APPROVED -> SUPERSEDED`), immutable version snapshots, diff comparison, comments. |
| **FR-07** | Human-in-the-Loop Approvals | Proposal queue, rationale/evidence/affected-artifact view, Approve / Edit & Approve / Reject / Request Revision, OCC conflict check, atomic baseline update. |
| **FR-08** | Automatic Phase Handoff | Prerequisite evaluator checking required artifacts, approvals, dependencies, and entry criteria; emits notifications and triggers downstream proposals. |
| **FR-09** | Change Impact Intelligence | Traceability links across 9 artifact tiers; recursive downstream impact graph; AI-proposed update drafts routed for approval. |
| **FR-10** | Central AI Orchestrator & 9 Agents | LangGraph stateful execution, context injection, schema validation, execution logs, permission enforcement. |
| **FR-11** | Model Router & Multi-LLM | Provider abstraction across OpenAI GPT, Ollama, and Custom SDLC LLM with timeouts, retries, fallbacks, provenance, and evaluation comparison. |
| **FR-12** | Project-Specific RAG | Document upload/ingestion, chunking, embeddings, `pgvector` semantic search filtered by `organization_id`, `project_id`, and user artifact permissions. |
| **FR-13** | ML Engineering Intelligence | Separate Scikit-learn pipelines for Effort Estimation, Risk Assessment, and Defect Prediction with model registry and real metric tracking. |
| **FR-14** | Testing, Security & DevOps | Test plans/cases/executions, defect tracking, security findings, release checklists, deployment records. |
| **FR-15** | GitHub Integration | OAuth/App connection, repository linking, branch/commit/PR traceability to tasks, verified webhook ingestion, CI status sync. |
| **FR-16** | Notifications & Audit | Real-time SSE + persistent notifications (no leaked secrets), cross-team activity timeline, immutable security audit log. |

---

## 2. Permission Primitives (8 Core Actions)

1. `view` — Read approved (and authorized draft) artifacts/items.
2. `create` — Author new drafts, items, or proposals.
3. `edit` — Modify authorized drafts (never silently mutates `APPROVED` baselines).
4. `submit_review` — Transition `DRAFT -> SUBMITTED_FOR_REVIEW`.
5. `approve` — Approve or Edit-and-Approve `PENDING_APPROVAL` proposals/gates.
6. `reject` — Reject or Request Revision on proposals.
7. `execute_sensitive` — Trigger production deployments, methodology changes, or destructive/external repo actions.
8. `manage_access` — Manage project members, roles, and project/artifact ACL overrides.

---

## 3. Role-Based Access Control (RBAC) Matrix

| Role | View | Create | Edit (Drafts) | Submit Review | Approve | Reject | Execute Sensitive | Manage Access | Primary Artifact Ownership |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Organization Admin** | All Org | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Org settings, members, policies |
| **Project Manager** | All Project | Yes | Yes | Yes | Yes (Plans/Gates) | Yes | Methodology/Release | Project ACL | Objectives, sprints, milestones, handoffs |
| **Business Analyst** | All Approved + Req Drafts | Req/Stories | Req/Stories | Yes | Req (if designated) | Yes | No | No | Business requirements, scope |
| **Requirements Engineer** | All Approved + Req Drafts | Req/Stories | Req/Stories | Yes | Req (if designated) | Yes | No | No | FR/NFRs, acceptance criteria |
| **Software Architect** | All Approved + Arch Drafts | Arch/API/DB | Arch/API/DB | Yes | Arch/Tech Baseline | Yes | No | No | Architecture diagrams, ADRs, DB/API specs |
| **UI/UX Designer** | All Approved + UI Drafts | UI/Wireframes | UI/Wireframes | Yes | UI (if designated) | Yes | No | No | Wireframes, design artifacts |
| **Frontend Developer** | Approved Req/Arch/UI + Code | Tasks/Code Ref | Own Code/Tasks | Yes | Peer Code (if rev.) | Yes | No | No | Frontend tasks, PR links |
| **Backend Developer** | Approved Req/Arch + Code | Tasks/Code Ref | Own Code/Tasks | Yes | Peer Code (if rev.) | Yes | No | No | Backend tasks, API impl, PR links |
| **Full-Stack Developer** | Approved Req/Arch/UI + Code | Tasks/Code Ref | Own Code/Tasks | Yes | Peer Code (if rev.) | Yes | No | No | Full-stack tasks, PR links |
| **QA / Test Engineer** | Approved Req/Arch/UI/Code + Tests | Test Plans/Cases/Defects | Own Tests | Yes | Test Baseline (if rev.) | Yes | No | No | Test plans, cases, executions, defects |
| **Security Engineer** | Code Refs/Arch/Tests/Findings | Security Reports | Security Reports | Yes | Security Gate | Yes | Security Waivers | No | Vulnerability reports, auth reviews |
| **DevOps Engineer** | Approved Impl/Tests/Sec + Infra | Release/CI Configs | Infra Drafts | Yes | Infra/Release Prep | Yes | Deploy (after gate) | No | Docker/CI/CD, deployment & rollback plans |
| **Data Analyst** | Approved Metrics/Analytics | Reports | Own Reports | Yes | No | No | No | No | Analytics dashboards & reports |
| **ML Engineer** | Approved Data/Models/Eval | ML Pipelines/Eval | Own ML Artifacts | Yes | Model Registry (if rev.) | Yes | Model Promotion | No | ML models, custom LLM training & evals |

### Cross-Team Visibility & Protection Policy
- **Shared Visibility != Shared Editing:** Every authorized project member can **view** approved upstream baselines (e.g., Developers view approved UI/UX & Architecture; Testers view approved Requirements, Designs, and PR links) without being able to overwrite another contributor's baseline.
- **Protected Approved Baselines:** Any change to an `APPROVED` artifact automatically creates a linked **revision proposal** (`PENDING_APPROVAL`) preserving the prior approved version until human approval completes.
- **Credential Isolation:** API keys, OAuth tokens, and webhook secrets are restricted to backend runtime/admin secret configuration and never returned in API responses, RAG chunks, or notifications.

---

## 4. Artifact Lifecycle & Approval Transitions

### Artifact State Machine
`DRAFT` -> `SUBMITTED_FOR_REVIEW` -> `PENDING_APPROVAL` -> `APPROVED` -> `SUPERSEDED`  
*(Rejected proposals transition to `REJECTED` and remain permanently in history without altering the current `APPROVED` version. Revision requests return to `DRAFT` or `REVISION_REQUESTED`.)*

### Approval Proposal Lifecycle
`PENDING` -> `APPROVED` | `EDITED_AND_APPROVED` | `REJECTED` | `REVISION_REQUESTED`

When `APPROVED` or `EDITED_AND_APPROVED` is executed:
1. Verify reviewer RBAC + project membership.
2. Verify `expected_version` matches current artifact/proposal `version` (Optimistic Concurrency Control).
3. Lock row (`SELECT ... FOR UPDATE`), apply new artifact version row, mark old approved version `SUPERSEDED` (if updating), update `artifact_relationships`, record `approval_decisions` + `audit_logs`, and write `outbox_events` in one atomic PostgreSQL transaction.
