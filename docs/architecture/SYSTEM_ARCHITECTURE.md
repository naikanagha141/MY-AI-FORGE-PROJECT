# AI-FORGE — System Architecture (Native Optimized Stack)

**Status:** Active Architecture (Docker & Cloud moved to [Future Prospects](../product/FUTURE_PROSPECTS.md))

---

## 1. Architectural Style: Zero-Broker Native Modular Monolith

AI-FORGE runs as a **single FastAPI modular monolith** backed by **native PostgreSQL 16 + `pgvector`** as the unified source of truth for relational data, vector embeddings, transactional background jobs, and advisory locks—eliminating Docker, Redis, MinIO, and cloud infrastructure complexity on Windows 11.

```text
+-------------------------------------------------------------------------+
|                       Frontend (Next.js App Router)                     |
|  TypeScript · Tailwind · TanStack Query v5 · React Flow · Recharts     |
+-----------------------------------+-------------------------------------+
                                    | HTTP REST (/api/v1) + SSE Events
                                    ▼
+-------------------------------------------------------------------------+
|                 Backend API (FastAPI Modular Monolith)                  |
|  Auth/RBAC · Orgs/Projects · Workflow Engine · Artifacts/Approvals      |
|  Traceability/Impact · GitHub Webhooks · Model Router · Health Probes   |
|                                                                         |
|  In-Process Concurrency Services:                                       |
|  - BackgroundOutboxWorker (asyncio loop polling FOR UPDATE SKIP LOCKED) |
|  - OrgEventBus (bounded asyncio.Queue Pub/Sub for SSE invalidation)     |
|  - LocalFileStorage (atomic temp-file + os.replace under ./storage/)    |
+-------------------+-----------------------------------+-----------------+
                    |                                   |
        Async SQLAlchemy 2.0                    Local Atomic Filesystem
        (psycopg v3, OCC + FOR UPDATE)          (./storage/artifacts)
                    |
                    ▼
+-------------------------------------------------------------------------+
|                   Native PostgreSQL 16 + pgvector                       |
|  - Relational Core, Artifact Versions & Approvals                       |
|  - Transactional Outbox Queue (FOR UPDATE SKIP LOCKED)                  |
|  - Transaction-Scoped Advisory Locks (pg_advisory_xact_lock)            |
|  - Permission-Filtered Vector Chunks (pgvector)                         |
+-------------------------------------------------------------------------+
```

---

## 2. Race-Condition & Failure-Mode Defenses

1. **Optimistic Concurrency Control (OCC):** Mutable tables (`artifacts`, `approval_requests`, `requirements`, `tasks`, `workflow_stages`) include `version INTEGER`. Stale writes fail cleanly with HTTP `409 Conflict`.
2. **Row-Level Locks (`SELECT ... FOR UPDATE`):** Approvals, baseline updates, and phase handoffs lock rows inside a single PostgreSQL ACID transaction.
3. **PostgreSQL `FOR UPDATE SKIP LOCKED` Outbox Queue:** Background notifications and SSE broadcasts are queued inside the same DB transaction (`outbox_events`) and claimed with `SKIP LOCKED`—zero split-brain between database and queue, and zero duplicate job execution.
4. **Transaction-Scoped Advisory Locks (`pg_advisory_xact_lock`):** Prevents concurrent workflow handoffs or duplicate agent triggers without needing Redis TTLs or Lua release scripts.
5. **Atomic Local Storage (`os.replace`):** File writes go to a same-directory temp file, flush/fsync, and atomically replace the target path with strict path-traversal rejection.
6. **Strict Async Session Isolation:** One `AsyncSession` per HTTP request or worker batch; never shared across parallel coroutines.
