"""Seven adaptive SDLC methodology templates with configurable stages, gates, and agents."""

from __future__ import annotations

from typing import Any


def _stage(
    key: str,
    name: str,
    *,
    required_artifacts: list[str],
    roles: list[str],
    agents: list[str],
    gate: bool = True,
    parallel: bool = False,
    depends_on: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "stage_key": key,
        "name": name,
        "approval_gate_required": gate,
        "is_parallel_allowed": parallel,
        "entry_criteria": {
            "required_upstream_stages": depends_on or [],
            "required_approved_artifact_types": required_artifacts,
        },
        "exit_criteria": {"gate_approval_required": gate},
        "assigned_roles": roles,
        "assigned_agents": agents,
    }


METHODOLOGY_TEMPLATES: dict[str, dict[str, Any]] = {
    "agile_scrum": {
        "name": "Agile / Scrum",
        "description": "Iterative sprint-based delivery with backlog refinement and continuous QA.",
        "stages": [
            _stage("requirements", "Backlog & Requirements", required_artifacts=[], roles=["business_analyst", "requirements_engineer"], agents=["requirements_agent"]),
            _stage("planning", "Sprint Planning & Estimation", required_artifacts=["REQUIREMENT"], roles=["project_manager"], agents=["planning_agent"], depends_on=["requirements"]),
            _stage("architecture", "Architecture & UI/UX Design", required_artifacts=["REQUIREMENT"], roles=["software_architect", "ui_ux_designer"], agents=["architecture_agent"], parallel=True, depends_on=["requirements"]),
            _stage("development", "Sprint Execution & Coding", required_artifacts=["ARCHITECTURE", "UI_DESIGN"], roles=["frontend_developer", "backend_developer", "fullstack_developer"], agents=["coding_agent"], depends_on=["planning", "architecture"]),
            _stage("testing", "QA & Security Verification", required_artifacts=["CODE_PROPOSAL"], roles=["qa_engineer", "security_engineer"], agents=["testing_agent", "security_agent"], parallel=True, depends_on=["development"]),
            _stage("release", "Sprint Review & Release", required_artifacts=["TEST_CASE"], roles=["devops_engineer", "project_manager"], agents=["devops_agent", "documentation_agent", "monitoring_agent"], depends_on=["testing"]),
        ],
    },
    "waterfall": {
        "name": "Waterfall",
        "description": "Sequential phase-gated SDLC with strict sign-off between stages.",
        "stages": [
            _stage("requirements", "Requirements Specification", required_artifacts=[], roles=["business_analyst", "requirements_engineer"], agents=["requirements_agent"]),
            _stage("architecture", "System Architecture & Design", required_artifacts=["REQUIREMENT"], roles=["software_architect", "ui_ux_designer"], agents=["architecture_agent"], depends_on=["requirements"]),
            _stage("development", "Implementation", required_artifacts=["ARCHITECTURE"], roles=["frontend_developer", "backend_developer"], agents=["coding_agent"], depends_on=["architecture"]),
            _stage("testing", "System Verification & QA", required_artifacts=["CODE_PROPOSAL"], roles=["qa_engineer"], agents=["testing_agent"], depends_on=["development"]),
            _stage("security", "Security Audit", required_artifacts=["TEST_CASE"], roles=["security_engineer"], agents=["security_agent"], depends_on=["testing"]),
            _stage("release", "Deployment & Maintenance", required_artifacts=["SECURITY_REPORT"], roles=["devops_engineer"], agents=["devops_agent", "documentation_agent", "monitoring_agent"], depends_on=["security"]),
        ],
    },
    "iterative": {
        "name": "Iterative",
        "description": "Repeated refinement cycles deepening scope and quality each pass.",
        "stages": [
            _stage("scope", "Core Scope & Initial Requirements", required_artifacts=[], roles=["project_manager", "requirements_engineer"], agents=["requirements_agent"]),
            _stage("refine_design", "Iterative Design & Prototyping", required_artifacts=["REQUIREMENT"], roles=["software_architect", "ui_ux_designer"], agents=["architecture_agent"], depends_on=["scope"]),
            _stage("refine_build", "Iterative Build & Test", required_artifacts=["ARCHITECTURE"], roles=["fullstack_developer", "qa_engineer"], agents=["coding_agent", "testing_agent"], parallel=True, depends_on=["refine_design"]),
            _stage("evaluate", "Cycle Evaluation & Release", required_artifacts=["TEST_CASE"], roles=["project_manager", "devops_engineer"], agents=["monitoring_agent", "devops_agent"], depends_on=["refine_build"]),
        ],
    },
    "incremental": {
        "name": "Incremental",
        "description": "Deliver shippable product slices sequentially atop a shared baseline.",
        "stages": [
            _stage("baseline", "Baseline Requirements & Architecture", required_artifacts=[], roles=["requirements_engineer", "software_architect"], agents=["requirements_agent", "architecture_agent"]),
            _stage("increment_plan", "Increment Slicing & Planning", required_artifacts=["REQUIREMENT", "ARCHITECTURE"], roles=["project_manager"], agents=["planning_agent"], depends_on=["baseline"]),
            _stage("increment_build", "Increment Build & Verification", required_artifacts=["USER_STORY"], roles=["backend_developer", "frontend_developer", "qa_engineer"], agents=["coding_agent", "testing_agent", "security_agent"], depends_on=["increment_plan"]),
            _stage("increment_release", "Increment Release", required_artifacts=["TEST_CASE"], roles=["devops_engineer"], agents=["devops_agent", "documentation_agent"], depends_on=["increment_build"]),
        ],
    },
    "v_model": {
        "name": "V-Model",
        "description": "Each specification stage is paired with a corresponding verification stage.",
        "stages": [
            _stage("requirements", "Requirements & Acceptance Test Design", required_artifacts=[], roles=["requirements_engineer", "qa_engineer"], agents=["requirements_agent", "testing_agent"]),
            _stage("system_design", "System Design & Integration Test Design", required_artifacts=["REQUIREMENT"], roles=["software_architect", "qa_engineer"], agents=["architecture_agent", "testing_agent"], depends_on=["requirements"]),
            _stage("coding", "Module Implementation & Unit Tests", required_artifacts=["ARCHITECTURE"], roles=["backend_developer", "frontend_developer"], agents=["coding_agent", "testing_agent"], depends_on=["system_design"]),
            _stage("verification", "Integration, System & Security Verification", required_artifacts=["CODE_PROPOSAL", "TEST_CASE"], roles=["qa_engineer", "security_engineer"], agents=["testing_agent", "security_agent"], depends_on=["coding"]),
            _stage("release", "Acceptance & Production Release", required_artifacts=["TEST_CASE"], roles=["devops_engineer", "project_manager"], agents=["devops_agent", "monitoring_agent"], depends_on=["verification"]),
        ],
    },
    "spiral": {
        "name": "Spiral",
        "description": "Risk-driven cycles combining objectives, risk prototyping, engineering, and review.",
        "stages": [
            _stage("objectives", "Cycle Objectives & Constraints", required_artifacts=[], roles=["project_manager", "business_analyst"], agents=["requirements_agent"]),
            _stage("risk_analysis", "Risk Assessment & Prototyping", required_artifacts=["REQUIREMENT"], roles=["software_architect", "security_engineer"], agents=["architecture_agent", "security_agent"], depends_on=["objectives"]),
            _stage("engineering", "Engineering & Validation", required_artifacts=["ARCHITECTURE"], roles=["fullstack_developer", "qa_engineer"], agents=["coding_agent", "testing_agent"], depends_on=["risk_analysis"]),
            _stage("next_cycle", "Customer Evaluation & Next-Cycle Plan", required_artifacts=["TEST_CASE"], roles=["project_manager", "devops_engineer"], agents=["planning_agent", "monitoring_agent"], depends_on=["engineering"]),
        ],
    },
    "hybrid": {
        "name": "Hybrid",
        "description": "Phase-gated requirements/architecture combined with Agile delivery sprints.",
        "stages": [
            _stage("requirements", "Gated Requirements Baseline", required_artifacts=[], roles=["business_analyst", "requirements_engineer"], agents=["requirements_agent"]),
            _stage("architecture", "Gated Architecture & Design Baseline", required_artifacts=["REQUIREMENT"], roles=["software_architect", "ui_ux_designer"], agents=["architecture_agent"], depends_on=["requirements"]),
            _stage("agile_delivery", "Agile Delivery Sprints", required_artifacts=["ARCHITECTURE"], roles=["project_manager", "fullstack_developer", "qa_engineer"], agents=["planning_agent", "coding_agent", "testing_agent"], parallel=True, depends_on=["architecture"]),
            _stage("security_release", "Security Gate & Release", required_artifacts=["TEST_CASE"], roles=["security_engineer", "devops_engineer"], agents=["security_agent", "devops_agent", "documentation_agent", "monitoring_agent"], depends_on=["agile_delivery"]),
        ],
    },
}
