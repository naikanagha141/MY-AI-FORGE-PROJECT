# Changelog

All notable changes to AI-FORGE are documented in this file.

## [Unreleased]

### Phase 2–8 Platform Implementation (Codebase Complete — Pending Local Dependency & Container Verification)
- **Database & Migrations:** Added full relational + `pgvector` ORM models (`planning.py`, `governance.py`, `extended.py`) and Alembic migrations (`0002_complete_sdlc_platform`, `0003_engineering_and_models`).
- **Auth, RBAC & Multi-Tenant APIs:** Implemented Argon2id + JWT auth (`/auth/register`, `/login`, `/refresh`, `/me`), 14-role × 8-permission RBAC policy (`rbac.py`) with `APPROVED` baseline protection, Organization Dashboard KPIs, Project Creation + Bookstore Reference Seed, and SSE event stream (`/events/stream`).
- **Adaptive SDLC & Governance:** Implemented all 7 methodology templates (`templates.py`), automatic prerequisite-checked Phase Handoff (`engine.py`, `readiness.py`), Kanban OCC updates, Shared Artifact Versioning, Unified Diff, and `SELECT ... FOR UPDATE` Approval Decisions (`governance.py`).
- **AI, RAG, ML & Impact Intelligence:** Implemented `ModelRouter` (OpenAI, Ollama, Custom SDLC LLM), 9 specialist agents (`registry.py`), approval-routed Orchestrator (`orchestrator.py`), permission-filtered RAG (`chunker.py`, `pipeline.py`), Scikit-learn Effort/Risk/Defect pipelines (`ml/pipelines.py`), and BFS Change Impact Intelligence (`impact_graph.py`, `impact.py`).
- **GitHub, QA, Security, DevOps & Frontend:** Implemented HMAC-SHA256 GitHub webhook verifier, QA/Security/Release/Analytics endpoints, LoRA preprocessing & training scaffolding (`model-training/`), production Docker Compose (`docker-compose.prod.yml`), and Next.js App Router frontend (`frontend/src/app/`) covering Global Level A and Project Level B workspaces + Playwright E2E spec.

### Phase 1 — Product, Requirements, Architecture & Wireframes
- Initialized repository, Phase 1 specifications, ER diagrams, API contracts, wireframes, and backend connectivity skeleton.
