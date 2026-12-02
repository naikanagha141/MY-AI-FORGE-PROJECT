# Changelog

All notable changes to AI-FORGE are documented in this file.

## [Unreleased]

### Architecture Optimization — Native Windows 11 Stack (Docker & Cloud Moved to Future Prospects)
- Removed Dockerfiles, Docker Compose, Redis, and MinIO dependencies from active runtime paths; documented Docker & Cloud deployment under `docs/product/FUTURE_PROSPECTS.md`.
- Replaced Redis distributed locks with PostgreSQL transaction-scoped advisory locks (`app/core/locks.py`).
- Replaced Redis + Taskiq broker with an in-process `asyncio` worker using PostgreSQL `FOR UPDATE SKIP LOCKED` (`app/core/job_queue.py`).
- Replaced Redis Pub/Sub with an in-process bounded `asyncio.Queue` `OrgEventBus` for SSE invalidations (`app/core/event_bus.py`).
- Replaced MinIO/S3 with atomic local filesystem storage (`app/core/storage.py`) using temp-file `fsync` + `os.replace` and path-traversal validation.
- Updated `backend/app/api/v1/endpoints/health.py`, `system.py`, `events.py`, `config.py`, `main.py`, `.env.example`, `.github/workflows/ci.yml`, and `infrastructure/deployment/backup-postgres.ps1`.

### Phase 2–8 Platform Implementation
- Implemented complete SQLAlchemy models & Alembic migrations (`0001`–`0003`), Auth/RBAC, 7 adaptive methodologies, Phase Handoff, Approval Center, 9 specialist agents, Model Router, RAG, Scikit-learn ML pipelines, Change Impact graph, GitHub webhook verification, and Next.js frontend.

### Phase 1 — Product, Requirements, Architecture & Wireframes
- Initialized repository, Phase 1 specifications, ER diagrams, API contracts, and 26+ UI wireframes.
