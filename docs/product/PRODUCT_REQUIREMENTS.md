# AI-FORGE — Product Requirements Document (PRD)

**Status:** Phase 1 Baseline (Approved Specification)  
**Product Name:** AI-FORGE  
**Full Title:** AI-Powered End-to-End Software Development Life Cycle Automation and Project Management Platform

---

## 1. Executive Summary & Vision

AI-FORGE is an enterprise, methodology-aware project management and software engineering platform built for internal software teams. It unifies conventional project governance (Jira-style tracking, shared artifacts, traceability, approvals) with a central AI orchestrator, nine specialist SDLC agents, project-scoped Retrieval-Augmented Generation (RAG), traditional ML engineering intelligence, and CI/CD release governance.

> **Core Mantra:** One organization dashboard. Multiple project workspaces. Nine specialist AI agents. Multiple AI models. One connected SDLC. Human-controlled decisions.

### Core Product Principle
AI-FORGE **must remain fully functional as a conventional project management and engineering workspace even when all AI services are unavailable**. AI agents propose and accelerate work; they never replace human ownership, bypass permissions, or silently overwrite approved baselines.

---

## 2. Target Users (14 Roles)

1. Organization Administrator
2. Project Manager
3. Business Analyst
4. Requirements Engineer
5. Software Architect
6. UI/UX Designer
7. Frontend Developer
8. Backend Developer
9. Full-Stack Developer
10. QA / Test Engineer
11. Security Engineer
12. DevOps Engineer
13. Data Analyst
14. Machine Learning Engineer

---

## 3. Two-Level Product Structure

### 3.1 Level A — Organization Management Dashboard
Post-authentication landing view scoped strictly to the user's authorized organization and projects:
- Portfolio counts: Total, Active, Completed, Delayed, At-Risk projects
- Cross-project health indicators, timelines, and milestone statuses
- Team capacity, workload distribution, and resource allocation
- Critical risks, blockers, test coverage, and open defect summaries
- Pending human approvals queue across authorized projects
- AI agent execution feed, notifications, recent activity, and engineering intelligence metrics

### 3.2 Level B — Individual Project Workspace
Dedicated, methodology-adaptive workspace per project sharing one connected source of truth across 15 functional sections:
1. Overview
2. Objectives and Scope
3. Requirements
4. Backlog and Tasks
5. Sprint Planning (or Phase/Milestone Planning depending on methodology)
6. Architecture and Design
7. Development and GitHub
8. Testing and QA
9. Security
10. DevOps and Releases
11. Analytics and ML
12. Documents
13. AI Agents
14. Approvals
15. Activity History

---

## 4. Five Core Architectural Pillars

1. **Adaptive SDLC Workflow Engine:** Supports Agile/Scrum, Waterfall, Iterative, Incremental, V-Model, Spiral, and Hybrid templates with configurable stages, entry/exit criteria, approval gates, and automated prerequisite-checked phase handoffs.
2. **Central AI Orchestrator & 9 Specialist Agents:** Stateful LangGraph orchestration routing tasks to Requirements, Planning/Estimation, Architecture/Design, Coding, Testing/QA, Security, Documentation, DevOps, and Monitoring/Intelligence agents.
3. **Project-Specific RAG & Memory:** Permission-filtered semantic retrieval over project artifacts and documents stored in PostgreSQL + `pgvector`.
4. **Traditional ML Engineering Intelligence:** Scikit-learn/Pandas/NumPy models for Effort Estimation, Risk Assessment, and Defect Prediction — evaluated rigorously and reporting "model unavailable / insufficient data" rather than fabricated metrics.
5. **Testing, Security, DevOps & Change Impact Intelligence:** Full traceability (`Requirement -> Epic -> Story -> Task -> Architecture -> Code -> Test -> Defect -> Release`), impact propagation proposals, Docker/GitHub Actions CI/CD, and security governance.

---

## 5. Non-Functional Requirements (NFR)

| ID | Category | Requirement |
| :--- | :--- | :--- |
| **NFR-01** | Concurrency & Integrity | Zero silent lost updates on concurrent approvals, artifact edits, or phase handoffs via Optimistic Concurrency Control (`version` + `409 Conflict`), PostgreSQL `SELECT ... FOR UPDATE`, and Transactional Outbox. |
| **NFR-02** | Multi-Tenancy & Isolation | Strict organization-level and project-level isolation enforced server-side on every query, API endpoint, background job, and RAG vector search. |
| **NFR-03** | Availability & Graceful Degradation | Core PM, Kanban, requirements, artifacts, and approvals operate independently of OpenAI, Ollama, or custom LLM availability. |
| **NFR-04** | Security | Argon2id password hashing, rotating refresh tokens, least-privilege RBAC, backend-only LLM/GitHub secrets, prompt-injection isolation for RAG chunks, signed GitHub webhooks. |
| **NFR-05** | Performance | Standard CRUD API p95 < 300ms under normal load; long-running AI/RAG/ML jobs execute asynchronously via Taskiq workers returning job IDs immediately. |
| **NFR-06** | Auditability | Immutable audit trail for all approvals, baseline modifications, permission changes, AI runs, and model provenance (provider, model name, prompt version, token/latency metrics). |
| **NFR-07** | Observability | Structured JSON logs with correlation/request IDs, `/health/live` and `/health/ready` probes, Prometheus-ready metrics hooks. |
| **NFR-08** | Reproducibility & Honesty | No fabricated ML accuracy, agent evaluation scores, or fake UI controls; unimplemented/untrained capabilities explicitly report their real status. |

---

## 6. Reference Demonstration Project — Bookstore Management System

AI-FORGE will validate end-to-end workflows, cross-team collaboration, and Change Impact Intelligence using a **Bookstore Management System** inside AI-FORGE supporting:
- Customer registration & login
- Book catalog & search (title, author, ISBN)
- Shopping cart & checkout
- Order management & inventory tracking
- Book returns (including the change-impact scenario where the return policy changes from **7 days to 14 days**, propagating impact reports and approval-gated update proposals across requirements, stories, tasks, UI, API, DB schema, code references, test cases, docs, and release readiness).
