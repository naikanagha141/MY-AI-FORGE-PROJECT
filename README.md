# AI-FORGE

**AI-Powered End-to-End Software Development Life Cycle (SDLC) Automation and Project Management Platform**

> **One organization dashboard. Multiple project workspaces. Nine specialist AI agents. Multiple AI models. One connected SDLC. Human-controlled decisions.**

---

## Current Status

- **Phase 1 (Product, Requirements, Architecture & Wireframes):** Completed (`docs/`).
- **Phase 2 Foundation (Backend Modular Skeleton & Connectivity):** Initialized (`backend/`, `infrastructure/`, `.github/workflows/`).
- **Not Yet Implemented:** Domain business CRUD endpoints, frontend Next.js application pages, LangGraph agent runtime, fine-tuned SDLC LLM, ML models, and live GitHub webhooks (scheduled across Phases 2–8).

---

## Core Architectural Pillars

1. **Adaptive SDLC Workflow Engine** — Supports Agile/Scrum, Waterfall, Iterative, Incremental, V-Model, Spiral, and Hybrid methodology templates with configurable gates and automatic approval-controlled phase handoffs.
2. **Central AI Orchestrator & 9 Specialist Agents** — Requirements, Planning/Estimation, Architecture/Design, Coding, Testing/QA, Security, Documentation, DevOps, and Monitoring/Engineering Intelligence agents coordinated via LangGraph.
3. **Project-Specific RAG & Memory** — Permission-aware semantic retrieval stored in PostgreSQL + `pgvector` with strict organization/project tenant isolation.
4. **Traditional ML Engineering Intelligence** — Separate Scikit-learn/Pandas/NumPy models for Effort Estimation, Risk Assessment, and Defect Prediction.
5. **Testing, Security, DevOps & Change Impact Intelligence** — End-to-end requirement-to-deployment traceability, optimistic concurrency control (`version` + `SELECT ... FOR UPDATE`), transactional outbox, and human-in-the-loop approvals.

---

## Concurrency & Race-Condition-Free Stack

- **Frontend:** Next.js (App Router), React, TypeScript, Tailwind CSS, TanStack Query v5, React Hook Form, Zod, React Flow, Recharts
- **Backend:** Python 3.12 (recommended for ML/AI wheel compatibility), FastAPI, Pydantic v2, SQLAlchemy 2.0 Async (`psycopg` v3), Alembic
- **Data & Queue:** PostgreSQL 16 + `pgvector` (single source of truth), Redis 7, Taskiq (native `asyncio` worker queue), MinIO/S3 (artifacts & model weights)
- **AI / ML:** LangGraph, OpenAI API, Ollama, Hugging Face Transformers + PEFT/LoRA, Scikit-learn, Pandas, NumPy

---

## Repository Structure

```text
ai-forge/
├── frontend/               # Next.js App Router application (Phase 2+)
├── backend/                # FastAPI modular monolith + Taskiq workers + Alembic
├── model-training/         # Custom SDLC LLM preprocessing, LoRA/QLoRA, eval
├── infrastructure/         # Docker Compose, CI/CD, monitoring, deployment configs
├── docs/                   # Phase 1 specifications, architecture, ER diagrams, wireframes
├── .github/workflows/      # GitHub Actions CI checks
├── .env.example            # Safe environment variable template
└── CHANGELOG.md            # Versioned progress log
```

---

## Quick Start (Windows 11 PowerShell)

See [docs/deployment/DEV_SETUP_WINDOWS.md](docs/deployment/DEV_SETUP_WINDOWS.md) for complete setup instructions, Docker Compose startup, and backend verification commands.

---

## Documentation Index

- [Implementation Roadmap](docs/product/IMPLEMENTATION_ROADMAP.md)
- [Product Requirements (PRD)](docs/product/PRODUCT_REQUIREMENTS.md)
- [Functional Specification](docs/product/FUNCTIONAL_SPECIFICATION.md)
- [System Architecture](docs/architecture/SYSTEM_ARCHITECTURE.md)
- [Database Design & ER Diagram](docs/database/DATABASE_DESIGN.md)
- [API Documentation & Contracts](docs/api/API_DOCUMENTATION.md)
- [UI/UX Wireframes](docs/wireframes/UI_WIREFRAMES.md)
- [Security Architecture](docs/security/SECURITY_ARCHITECTURE.md)
