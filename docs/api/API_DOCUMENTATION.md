# AI-FORGE — API Contracts & Endpoint Design

**Status:** Phase 1 Baseline  
**Base Prefix:** `/api/v1`  
**Format:** JSON (`application/json`), Pydantic v2 strict validation, RFC-7807-style structured errors.

---

## 1. Cross-Cutting API Conventions

- **Authentication:** `Authorization: Bearer <access_jwt>` (short-lived) + HTTP-only rotating refresh token endpoint.
- **Optimistic Concurrency:** `PUT`/`PATCH`/`POST` state transitions accept `version` (or `If-Match` header) and return `409 Conflict` with `{ "code": "VERSION_CONFLICT", "current_version": N }` on stale updates.
- **Idempotency:** Mutating endpoints and agent triggers accept `Idempotency-Key` header.
- **Async Jobs:** Long-running agent, RAG ingestion, and ML training calls return `202 Accepted` with `{ "job_id": "...", "status_url": "/api/v1/jobs/{job_id}" }`.
- **Pagination:** Cursor or `?page=1&page_size=25` returning `{ "items": [...], "total": N, "page": 1, "page_size": 25 }`.

---

## 2. Core Endpoint Groups

| Group | Method & Path | Purpose | Status |
| :--- | :--- | :--- | :--- |
| **Health** | `GET /api/v1/health/live` | Process liveness probe | **Implemented (Phase 2 Skeleton)** |
| **Health** | `GET /api/v1/health/ready` | Live PostgreSQL + Redis readiness check | **Implemented (Phase 2 Skeleton)** |
| **System** | `GET /api/v1/system/info` | Non-sensitive runtime & stack capabilities | **Implemented (Phase 2 Skeleton)** |
| **Auth** | `POST /api/v1/auth/{register,login,refresh,logout,recover}` | Identity & rotating token lifecycle | Phase 2 |
| **Orgs** | `GET/POST /api/v1/organizations`, `.../members` | Multi-tenant orgs & RBAC memberships | Phase 2 |
| **Projects** | `GET/POST /api/v1/projects`, `GET/PATCH /api/v1/projects/{id}` | Project CRUD, methodology binding, dashboard metrics | Phase 2 |
| **Workflows** | `GET /api/v1/methodologies`, `GET/PUT /api/v1/projects/{id}/workflow` | Adaptive SDLC stages, gates, handoff readiness | Phase 3 |
| **Planning** | `/api/v1/projects/{id}/{requirements,epics,stories,tasks,sprints}` | Requirements, Kanban, Backlog, Sprints | Phase 3 |
| **Artifacts** | `GET/POST /api/v1/projects/{id}/artifacts`, `.../versions`, `.../diff` | Shared artifact library & version history | Phase 3 |
| **Approvals** | `GET /api/v1/approvals`, `POST /api/v1/approvals/{id}/decide` | Approve / Edit & Approve / Reject / Revision | Phase 3–4 |
| **Traceability** | `GET /api/v1/projects/{id}/traceability`, `POST .../impact-analysis` | Dependency graph & Change Impact reports | Phase 6 |
| **AI & Agents** | `POST /api/v1/projects/{id}/agents/{agent_key}/run`, `GET /api/v1/jobs/{job_id}` | Async LangGraph agent execution & status | Phase 4 |
| **Models** | `GET/POST /api/v1/models`, `POST /api/v1/models/compare` | Model Router config & evaluation runs | Phase 4–5 |
| **RAG** | `POST /api/v1/projects/{id}/documents`, `POST .../rag/query` | Ingestion & permission-filtered search | Phase 5 |
| **ML** | `POST /api/v1/projects/{id}/ml/{estimate,risk,defects}` | Effort, risk, defect prediction endpoints | Phase 6 |
| **Eng / QA** | `/api/v1/projects/{id}/{tests,defects,security,releases}` | QA, Security findings, DevOps releases | Phase 6–7 |
| **GitHub** | `POST /api/v1/integrations/github/webhook`, `.../connect` | Signed webhooks & repo/PR links | Phase 7 |
| **Events** | `GET /api/v1/events/stream` | SSE real-time cache invalidation stream | Phase 2–3 |
