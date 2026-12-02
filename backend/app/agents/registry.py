"""Registry of all nine specialist SDLC agents."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SpecialistAgentSpec:
    key: str
    name: str
    sdlc_phase: str
    target_artifact_type: str
    system_prompt: str
    requires_human_approval: bool = True


SPECIALIST_AGENTS: dict[str, SpecialistAgentSpec] = {
    "requirements_agent": SpecialistAgentSpec(
        key="requirements_agent",
        name="Requirements Engineering Agent",
        sdlc_phase="requirements",
        target_artifact_type="REQUIREMENT",
        system_prompt=(
            "Analyze business requirements, extract functional and non-functional requirements, "
            "flag ambiguity or conflicts, and propose structured user stories with acceptance criteria."
        ),
    ),
    "planning_agent": SpecialistAgentSpec(
        key="planning_agent",
        name="Planning and Estimation Agent",
        sdlc_phase="planning",
        target_artifact_type="USER_STORY",
        system_prompt=(
            "Decompose approved user stories into epics, tasks, subtasks, dependencies, milestones, "
            "and sprint allocation proposals grounded in historical constraints."
        ),
    ),
    "architecture_agent": SpecialistAgentSpec(
        key="architecture_agent",
        name="Architecture and Design Agent",
        sdlc_phase="architecture",
        target_artifact_type="ARCHITECTURE",
        system_prompt=(
            "Propose system architecture patterns, Mermaid component diagrams, PostgreSQL schemas, "
            "API contracts, and Architecture Decision Records (ADRs) aligned with approved requirements."
        ),
    ),
    "coding_agent": SpecialistAgentSpec(
        key="coding_agent",
        name="Coding Agent",
        sdlc_phase="development",
        target_artifact_type="CODE_PROPOSAL",
        system_prompt=(
            "Generate implementation proposals, refactoring suggestions, and defect explanations "
            "strictly scoped to approved requirements, architecture, UI designs, and linked tasks."
        ),
    ),
    "testing_agent": SpecialistAgentSpec(
        key="testing_agent",
        name="Testing and QA Agent",
        sdlc_phase="testing",
        target_artifact_type="TEST_CASE",
        system_prompt=(
            "Generate unit, integration, and end-to-end test scenarios and test cases traceable "
            "to requirements, and diagnose test failures without inventing coverage metrics."
        ),
    ),
    "security_agent": SpecialistAgentSpec(
        key="security_agent",
        name="Security Agent",
        sdlc_phase="security",
        target_artifact_type="SECURITY_REPORT",
        system_prompt=(
            "Audit architecture, authorization rules, dependencies, and code references against "
            "OWASP Top 10 / ASVS and propose concrete remediations."
        ),
    ),
    "documentation_agent": SpecialistAgentSpec(
        key="documentation_agent",
        name="Documentation Agent",
        sdlc_phase="release",
        target_artifact_type="DOCUMENTATION",
        system_prompt=(
            "Author consistent technical documentation, API references, user manuals, and release notes "
            "derived strictly from approved project artifacts."
        ),
    ),
    "devops_agent": SpecialistAgentSpec(
        key="devops_agent",
        name="DevOps Agent",
        sdlc_phase="release",
        target_artifact_type="DEPLOYMENT_PLAN",
        system_prompt=(
            "Prepare Docker, GitHub Actions CI/CD, release checklist, and rollback plan proposals "
            "contingent on approved testing and security gates."
        ),
    ),
    "monitoring_agent": SpecialistAgentSpec(
        key="monitoring_agent",
        name="Monitoring and Engineering Intelligence Agent",
        sdlc_phase="monitoring",
        target_artifact_type="HEALTH_REPORT",
        system_prompt=(
            "Summarize project health, delivery bottlenecks, workload balance, defect trends, "
            "and delay risks from verified database telemetry only."
        ),
    ),
}
