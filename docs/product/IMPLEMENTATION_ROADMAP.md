# AI-FORGE — Eight-Phase Implementation Roadmap & GitHub Governance

**Status:** Phase 1 Complete (Documentation Baseline); Phase 2 Foundation Active

---

## 1. Phase Overview & Acceptance Gates

| Phase | Branch | Focus & Key Deliverables | Status |
| :--- | :--- | :--- | :--- |
| **Phase 1** | `feature/phase-01-foundation` | Product specs, RBAC matrix, workflows, 26+ UI wireframes, system/AI/RAG/ML/security architecture, DB ER design, API contracts, repo initialization | **Completed (with Phase 2 skeleton)** |
| **Phase 2** | `feature/phase-02-core-platform` | FastAPI + Next.js shell, auth (Argon2id + JWT), orgs, RBAC, projects, org dashboard, notifications, activity & audit logs | **Foundation Initialized (DB/Redis connectivity)** |
| **Phase 3** | `feature/phase-03-sdlc-workspace` | Requirements, stories, epics, tasks, Kanban, sprints, methodology templates, workflow engine, artifact versioning, phase handoff | Planned |
| **Phase 4** | `feature/phase-04-agent-framework` | Provider-independent Model Router, OpenAI + Ollama, LangGraph orchestrator, async jobs, first 3 agents, human approvals | Planned |
| **Phase 5** | `feature/phase-05-custom-llm-rag` | Dataset prep, LoRA/QLoRA custom SDLC LLM fine-tuning & eval, pgvector ingestion/chunking/permission-aware RAG | Planned |
| **Phase 6** | `feature/phase-06-advanced-agents-ml` | Remaining 6 agents, Effort/Risk/Defect Scikit-learn models, Change Impact Intelligence & traceability graph | Planned |
| **Phase 7** | `feature/phase-07-quality-security` | Unit/integration/E2E tests (Pytest + Playwright), security/secret/container scans, full GitHub webhooks & CI/CD | Planned |
| **Phase 8** | `feature/phase-08-analytics-release` | Model comparison & ML dashboards, prod Docker, backup/recovery, final validation & release | Planned |

---

## 2. Git Branching & Quality Gate Rules

- `main` is protected; all phase work occurs on `feature/phase-XX-...` branches.
- Every phase must pass linting (`ruff`, `eslint`), static type checking (`mypy`/`pyright`, `tsc`), automated tests (`pytest`, `playwright`), and secret checks before PR merge.
- Large datasets and model weights are stored in MinIO/S3 object storage and excluded via `.gitignore`.
