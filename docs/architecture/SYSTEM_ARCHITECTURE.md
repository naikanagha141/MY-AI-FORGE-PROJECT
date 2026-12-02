# AI-FORGE — System Architecture

**Status:** Phase 1 Baseline

---

## 1. Architectural Style: Concurrency-Safe Modular Monolith

AI-FORGE is designed as a **modular monolith** with strict module boundaries, backed by a **single transactional source of truth (PostgreSQL 16 + `pgvector`)**, **Redis 7** (distributed locks, Pub/Sub, Taskiq broker), and **MinIO/S3** (large documents and model weights).

```text
+-------------------------------------------------------------------------+
|                       Frontend (Next.js App Router)                     |
|  TypeScript · Tailwind · TanStack Query v5 · React Flow · Recharts     |
+-----------------------------------+-------------------------------------+
                                    | HTTPS REST (/api/v1) + SSE Events
                                    ▼
+-------------------------------------------------------------------------+
|                 Backend API (FastAPI Modular Monolith)                  |
|  Auth/RBAC · Orgs/Projects · Workflow Engine · Artifacts/Approvals      |
|  Traceability/Impact · GitHub Webhooks · Model Router · Health Probes   |
+-------------------+-----------------------------------+-----------------+
                    |                                   |
        Async SQLAlchemy 2.0                    Redis 7 (Locks, Pub/Sub,
        (psycopg v3, OCC + FOR UPDATE)          Taskiq Queue)
                    |                                   |
                    ▼                                   ▼
+-----------------------------------+   +---------------------------------+
|   PostgreSQL 16 + pgvector        |   | Taskiq Async Workers & ML Pool  |
|   - Relational Core & Outbox      |   | - LangGraph 9-Agent Orchestrator|
|   - Artifact Versions & Approvals |   | - RAG Ingestion & Embeddings    |
|   - Vector Chunks (pgvector)      |   | - Scikit-learn / LoRA Eval Jobs |
+-----------------------------------+   +---------------------------------+
                                                        |
                                        +---------------+-----------------+
                                        ▼               ▼                 ▼
                                   OpenAI API     Ollama Local     Custom SDLC LLM
                                                  MinIO / S3 (Artifacts & Weights)
```

---

## 2. Race-Condition & Failure-Mode Defenses

1. **Optimistic Concurrency Control (OCC):** Mutable tables (`artifacts`, `approval_requests`, `requirements`, `tasks`, `workflow_stages`) include an integer `version` column. Updates require matching `version` and return HTTP `409 Conflict` if stale.
2. **Row-Level Locking (`SELECT ... FOR UPDATE`):** Critical transitions (approval acceptance, baseline superseding, automatic phase handoff) lock target rows inside a single DB transaction.
3. **Transactional Outbox (`outbox_events`):** Background agent triggers, RAG indexing, and notification dispatches are written to `outbox_events` inside the same ACID commit as the domain mutation, eliminating phantom-job races where a worker queries uncommitted rows.
4. **Strict Session Isolation:** One `AsyncSession` per HTTP request or Taskiq task; never shared across concurrent `asyncio.gather` coroutines.
5. **Distributed Idempotency Locks:** Redis locks (`SET NX PX`) + PostgreSQL unique idempotency keys guard GitHub webhooks (`delivery_id`), agent runs, and outbox consumers against duplicate execution.
6. **Real-Time UI Sync via SSE:** FastAPI streams Redis Pub/Sub invalidation events to connected browsers so TanStack Query refreshes stale views immediately.
