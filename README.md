# AI-FORGE

**AI-Powered End-to-End Software Development Life Cycle (SDLC) Automation and Project Management Platform**

> **One organization dashboard. Multiple project workspaces. Nine specialist AI agents. Multiple AI models. One connected SDLC. Human-controlled decisions.**

---

## Optimized Native Stack (No Docker / Cloud Required Locally)

Docker and Cloud deployment (AWS/Azure) have been moved to [Future Prospects](docs/product/FUTURE_PROSPECTS.md) so AI-FORGE runs lean and race-condition-free natively on Windows 11:

- **Frontend:** Next.js (App Router), React, TypeScript, Tailwind CSS, TanStack Query v5, React Hook Form, Zod, React Flow, Recharts
- **Backend:** Python 3.12, FastAPI modular monolith, Pydantic v2, SQLAlchemy 2.0 Async (`psycopg` v3), Alembic
- **Database, Locks & Queue:** Native **PostgreSQL 16 + `pgvector`** (single ACID source of truth, `FOR UPDATE SKIP LOCKED` outbox worker, `pg_advisory_xact_lock` transaction locks)
- **Realtime & Storage:** In-process `asyncio` SSE `OrgEventBus` + atomic `LocalFileStorage` (`./storage/`)
- **AI / ML:** LangGraph, OpenAI API, Ollama, Hugging Face Transformers + PEFT/LoRA, Scikit-learn, Pandas, NumPy

---

## Documentation Index

- [Windows 11 Local Setup Guide](docs/deployment/DEV_SETUP_WINDOWS.md)
- [Future Prospects (Docker & Cloud)](docs/product/FUTURE_PROSPECTS.md)
- [Honest Delivery & Verification Status](docs/product/DELIVERY_STATUS_REPORT.md)
- [Product Requirements (PRD)](docs/product/PRODUCT_REQUIREMENTS.md)
- [Functional Specification & RBAC](docs/product/FUNCTIONAL_SPECIFICATION.md)
- [System Architecture](docs/architecture/SYSTEM_ARCHITECTURE.md)
- [Database Design & ER Diagram](docs/database/DATABASE_DESIGN.md)
- [API Documentation & Contracts](docs/api/API_DOCUMENTATION.md)
- [UI/UX Wireframes](docs/wireframes/UI_WIREFRAMES.md)
