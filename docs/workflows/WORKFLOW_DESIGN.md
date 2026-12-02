# AI-FORGE — Adaptive SDLC Workflow & Phase Handoff Design

**Status:** Phase 1 Baseline

---

## 1. Methodology Templates (7 Supported Models)

Projects select a methodology template at creation (customizable via project workflow settings with PM/Admin approval):

1. **Agile / Scrum:** Product Backlog -> Sprint Planning -> Sprint Execution (Design/Dev/Test loop) -> Sprint Review & QA Gate -> Release & Monitoring.
2. **Waterfall:** Requirements Gate -> System Architecture & Design Gate -> Implementation Gate -> Verification/QA Gate -> Security Gate -> Deployment Gate -> Maintenance.
3. **Iterative:** Core Scope Definition -> Repeated Refinement Cycles (Analyze -> Design -> Build -> Evaluate) -> Release Stabilization.
4. **Incremental:** Baseline Architecture -> Increment 1..N (Requirements Slice -> Design -> Build -> Test -> Deploy Increment) -> Full System Consolidation.
5. **V-Model:** Requirements <-> Acceptance Test Design | System Design <-> Integration Test Design | Module Design <-> Unit Test Design | Coding at vertex -> Verification & Release.
6. **Spiral:** Quadrant Cycles per iteration: Objective Setting -> Risk Analysis & Prototyping -> Engineering & Validation -> Next-Cycle Planning.
7. **Hybrid:** Organization-composed template combining sequential governance gates (e.g., Requirements & Architecture sign-off) with iterative/Agile delivery sprints and parallel QA/Security streams.

---

## 2. Configurable Stage Schema

Each `workflow_stage` defines:
- `stage_key`, `name`, `sequence_order`, `is_parallel_allowed`
- `depends_on_stage_ids` (DAG edges)
- `entry_criteria` (required upstream statuses, mandatory approved artifact types)
- `exit_criteria` (required deliverables & test/security thresholds)
- `assigned_roles` & `assigned_agent_keys`
- `approval_gate_required` (boolean + required reviewer roles)

---

## 3. Automatic Approval-Controlled Phase Handoff

Handoff automates **readiness detection, notification, and downstream proposal generation**, NEVER unapproved baseline mutation.

```text
[Upstream Artifact Approved / Task Completed]
        │
        ▼ (Transactional Outbox -> Taskiq Worker + Postgres Row Lock)
[Evaluate Downstream Stage Entry Criteria]
   ├─ Missing required artifacts or approvals? ──► Remain BLOCKED / IN_PROGRESS
   └─ All prerequisites & gates satisfied?
         │
         ▼
[Transition Stage -> READY / ACTIVE]
   ├─ Make approved upstream artifacts visible in Shared Workspace
   ├─ Notify assigned human roles (SSE + Notification table)
   └─ Trigger configured Specialist Agent(s) to generate DRAFT proposals
         │
         ▼
[Route Generated Proposals -> Human Approval Center]
```

### Reference End-to-End Handoff (Designer -> Developer -> Tester -> Release)
1. **Requirements Agent** analyzes business brief -> proposes FR/NFRs & User Stories -> **Human Reviewer approves**.
2. Handoff unlocks **Architecture & Design**: **Architecture Agent** proposes ADRs/DB/API specs -> **Architect approves**; **UI/UX Designer** creates wireframes -> **Human Reviewer approves**.
3. Handoff unlocks **Development**: Developers view approved Requirements, Architecture, and Designs; **Coding Agent** generates code proposals -> **Human Reviewer approves** before merge.
4. Handoff unlocks **Testing & Security**: Testers view approved Requirements, Designs, and GitHub PR refs; **Testing Agent** generates test cases; **Security Agent** audits code/architecture -> **Human Reviewers approve** baselines & security gate.
5. Handoff unlocks **DevOps & Release**: **DevOps Agent** builds release checklist & rollback plan -> **Authorized Reviewer approves** deployment.

---

## 4. Change Impact Intelligence Propagation Flow

Example: **Bookstore Management System** return policy changes from **7 days to 14 days**.
1. Updated Requirement creates a new revision proposal (`PENDING_APPROVAL` or approved new version).
2. **Traceability Engine** traverses `artifact_relationships` (`Requirement -> Epic -> Story -> Task -> Architecture/API/DB -> Code Ref -> Test Case -> Defect -> Release`).
3. **Impact Analyzer** produces an **Impact Report** listing affected artifacts, SDLC phases, confidence scores, and evidence.
4. Notifications alert each artifact owner; relevant agents draft **proposed revisions** (never silently applied).
5. Reviewers inspect Old-vs-Proposed diffs and approve/reject per affected artifact, preserving full audit history.
