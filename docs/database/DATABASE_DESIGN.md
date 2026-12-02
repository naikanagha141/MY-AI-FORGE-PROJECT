# AI-FORGE — Database Design & ER Architecture

**Status:** Phase 1 Baseline  
**Engine:** PostgreSQL 16 + `pgvector` extension

---

## 1. Design Principles

- **UUID Primary Keys** (`uuidv4` / `gen_random_uuid()`), `created_at` & `updated_at` (`TIMESTAMPTZ`), and `deleted_at` for soft deletion where appropriate.
- **Tenant & Project Isolation:** Almost all domain entities carry `organization_id` and (where project-scoped) `project_id` with composite indexes.
- **Optimistic Concurrency Control:** Mutable entities carry `version INTEGER NOT NULL DEFAULT 1`.
- **Single Source of Truth:** Vector embeddings (`document_chunks.embedding`) live in PostgreSQL alongside relational permissions—never in an unauthenticated external vector store.

---

## 2. Entity-Relationship Diagram

```mermaid
erDiagram
    organizations ||--o{ organization_members : has
    users ||--o{ organization_members : joins
    roles ||--o{ organization_members : assigned
    roles ||--o{ role_permissions : grants
    permissions ||--o{ role_permissions : mapped

    organizations ||--o{ projects : owns
    methodologies ||--o{ projects : templates
    projects ||--o{ project_members : includes
    users ||--o{ project_members : participates

    projects ||--o{ workflow_definitions : configures
    workflow_definitions ||--o{ workflow_stages : contains
    workflow_stages ||--o{ workflow_transitions : connects

    projects ||--o{ requirements : defines
    projects ||--o{ epics : plans
    epics ||--o{ user_stories : groups
    user_stories ||--o{ tasks : decomposes
    tasks ||--o{ subtasks : breaks_down
    projects ||--o{ sprints : schedules

    projects ||--o{ artifacts : stores
    artifacts ||--o{ artifact_versions : tracks
    artifacts ||--o{ artifact_relationships : links
    artifacts ||--o{ approval_requests : governs
    approval_requests ||--o{ approval_decisions : records

    projects ||--o{ documents : holds
    documents ||--o{ document_chunks : embeds

    projects ||--o{ agent_runs : executes
    agent_definitions ||--o{ agent_runs : runs_as
    agent_runs ||--o{ agent_messages : logs
    model_configurations ||--o{ model_runs : invokes

    projects ||--o{ test_plans : verifies
    test_plans ||--o{ test_cases : contains
    test_cases ||--o{ test_executions : runs
    projects ||--o{ defects : tracks
    projects ||--o{ security_findings : audits
    projects ||--o{ releases : ships
    releases ||--o{ deployments : deploys
```

---

## 3. Complete Domain Table Catalog

| Domain | Tables |
| :--- | :--- |
| **Identity & Org** | `organizations`, `users`, `organization_members`, `roles`, `permissions`, `role_permissions`, `refresh_tokens` |
| **Projects & Workflows** | `projects`, `project_members`, `methodologies`, `workflow_definitions`, `workflow_stages`, `workflow_transitions` |
| **Planning & Requirements** | `requirements`, `epics`, `user_stories`, `tasks`, `subtasks`, `sprints`, `dependencies` |
| **Artifacts & Memory** | `artifacts`, `artifact_versions`, `artifact_relationships`, `documents`, `document_chunks` (`vector(1536)` / configurable) |
| **AI & Model Router** | `agent_definitions`, `agent_runs`, `agent_messages`, `model_registry`, `model_configurations`, `model_runs` |
| **Governance & Outbox** | `approval_requests`, `approval_decisions`, `audit_logs`, `activity_logs`, `notifications`, `outbox_events` |
| **Engineering & QA** | `test_plans`, `test_cases`, `test_executions`, `defects`, `security_findings`, `releases`, `deployments` |
| **GitHub Integration** | `github_connections`, `repository_links`, `github_webhook_events` |
| **ML Intelligence** | `ml_models`, `ml_predictions`, `ml_evaluation_runs`, `evaluation_results` |

---

## 4. Key Concurrency Constraints

- `CREATE UNIQUE INDEX uq_pending_approval_per_artifact ON approval_requests (artifact_id) WHERE status = 'PENDING';`
- `CREATE UNIQUE INDEX uq_github_delivery ON github_webhook_events (delivery_id);`
- `CREATE INDEX ix_outbox_unprocessed ON outbox_events (status, next_attempt_at) WHERE status IN ('PENDING', 'RETRY');`
- `CREATE INDEX ix_chunks_org_project ON document_chunks (organization_id, project_id);`
