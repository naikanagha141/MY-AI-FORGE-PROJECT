# AI-FORGE — AI Orchestrator, 9 Specialist Agents & Model Router Design

**Status:** Phase 1 Baseline

---

## 1. Central AI Orchestrator (LangGraph)

The orchestrator coordinates stateful multi-step execution via **LangGraph** with PostgreSQL-backed checkpointing:

1. **Context & Auth Guard:** Validate `organization_id`, `project_id`, user RBAC, and current SDLC stage.
2. **Permission-Aware RAG Fetch:** Retrieve approved upstream artifacts & authorized chunks (`pgvector`).
3. **Agent Dispatch:** Route to the appropriate specialist agent node.
4. **Model Router Call:** Execute against OpenAI, Ollama, or Custom SDLC LLM with Pydantic structured output validation + retries/fallback.
5. **Impact & Proposal Creation:** Write generated outputs as `DRAFT` / `PENDING_APPROVAL` proposals (never silent baseline overwrites).
6. **Audit & Notify:** Record `agent_runs`, `model_runs`, `audit_logs`, and `outbox_events`.

---

## 2. Nine Specialist Agents

| # | Agent | Primary Inputs | Structured Proposal Outputs |
| :-: | :--- | :--- | :--- |
| 1 | **Requirements Engineering** | Business brief, existing FR/NFRs | Ambiguity/conflict report, FR/NFRs, User Stories, Acceptance Criteria |
| 2 | **Planning & Estimation** | Approved stories, ML effort priors, capacity | Epics, Tasks/Subtasks, Dependencies, Sprint/Milestone proposals |
| 3 | **Architecture & Design** | Approved FR/NFRs, project constraints | ADRs, Component diagrams (Mermaid), DB schema, API contracts |
| 4 | **Coding** | Approved Arch, UI/UX, Task spec, repo context | Code patch proposals, refactoring notes, PR-linked explanations |
| 5 | **Testing & QA** | Approved Reqs, Designs, PR diffs | Test scenarios, Test cases, Unit/Integration/E2E skeletons, Defect triage |
| 6 | **Security** | Code refs, Arch, Dependencies, Auth rules | OWASP findings, remediation proposals, gate readiness checks |
| 7 | **Documentation** | Approved artifacts across phases | API docs, Release notes, User guides, Architecture summaries |
| 8 | **DevOps** | Test/Security pass evidence, Infra configs | Dockerfiles, GitHub Actions proposals, Deployment & Rollback plans |
| 9 | **Monitoring & Intelligence** | Project metrics, ML risk/defect scores, velocity | Health summaries, bottleneck alerts, delay warnings |

---

## 3. Provider-Independent Model Router

All agents call a unified `ModelRouter.generate(task_type, schema, messages, policy)` interface:
- **Providers:** `OpenAIProvider` (backend-only API key), `OllamaProvider` (local runtime with health check & model tag tracking), `CustomSDLCLLMProvider` (fine-tuned LoRA/QLoRA inference endpoint).
- **Resilience:** Per-provider timeout, exponential backoff, circuit-breaker/fallback policy, strict JSON schema validation, and token/latency/cost provenance logged to `model_runs`.
