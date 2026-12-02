"""Organizations, Projects, Methodologies, Dashboard KPIs, and Bookstore Reference Seed."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.core.deps import CurrentUserContext, enforce_permission, get_current_user
from app.core.security import PermissionAction
from app.models.extended import AgentRun, Defect, TestCase
from app.models.foundation import AuditLog, Methodology, Project, ProjectMember, Role
from app.models.governance import ActivityLog, ApprovalRequest, Artifact, ArtifactRelationship, ArtifactVersion, WorkflowDefinition, WorkflowStage
from app.models.planning import Epic, Requirement, Sprint, Task, UserStory
from app.schemas.domain import ProjectCreateRequest, ProjectResponse
from app.workflows.templates import METHODOLOGY_TEMPLATES

router = APIRouter(tags=["projects"])


async def _ensure_methodologies(session: AsyncSession) -> dict[str, Methodology]:
    existing = (await session.execute(select(Methodology))).scalars().all()
    by_key = {m.key: m for m in existing}
    for key, tpl in METHODOLOGY_TEMPLATES.items():
        if key not in by_key:
            m = Methodology(
                key=key,
                name=str(tpl["name"]),
                description=str(tpl["description"]),
                template_config=tpl,
            )
            session.add(m)
            by_key[key] = m
    await session.flush()
    return by_key


async def _create_project_workflow(
    session: AsyncSession,
    *,
    organization_id: uuid.UUID,
    project_id: uuid.UUID,
    methodology_key: str,
) -> WorkflowDefinition:
    tpl = METHODOLOGY_TEMPLATES.get(methodology_key, METHODOLOGY_TEMPLATES["agile_scrum"])
    wf_def = WorkflowDefinition(
        organization_id=organization_id,
        project_id=project_id,
        methodology_key=methodology_key,
        name=f"{tpl['name']} Workflow",
    )
    session.add(wf_def)
    await session.flush()

    for idx, stage in enumerate(tpl["stages"], start=1):
        session.add(
            WorkflowStage(
                organization_id=organization_id,
                project_id=project_id,
                workflow_definition_id=wf_def.id,
                stage_key=stage["stage_key"],
                name=stage["name"],
                sequence_order=idx,
                status="ACTIVE" if idx == 1 else "LOCKED",
                approval_gate_required=bool(stage["approval_gate_required"]),
                is_parallel_allowed=bool(stage.get("is_parallel_allowed", False)),
                entry_criteria=stage["entry_criteria"],
                exit_criteria=stage["exit_criteria"],
                assigned_roles=stage["assigned_roles"],
                assigned_agents=stage["assigned_agents"],
            )
        )
    return wf_def


@router.get("/methodologies")
async def list_methodologies() -> list[dict[str, Any]]:
    """Return all 7 supported SDLC methodology templates."""
    return [
        {
            "key": key,
            "name": tpl["name"],
            "description": tpl["description"],
            "stages": tpl["stages"],
        }
        for key, tpl in METHODOLOGY_TEMPLATES.items()
    ]


@router.get("/dashboard/summary")
async def organization_dashboard_summary(
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    """Level A Organization Management Dashboard KPIs scoped to tenant."""
    enforce_permission(user, PermissionAction.VIEW)
    org_id = user.organization_id

    projects = (
        await session.execute(
            select(Project).where(Project.organization_id == org_id, Project.deleted_at.is_(None))
        )
    ).scalars().all()

    pending_approvals = (
        await session.execute(
            select(func.count(ApprovalRequest.id)).where(
                ApprovalRequest.organization_id == org_id,
                ApprovalRequest.status == "PENDING",
            )
        )
    ).scalar_one()

    open_defects = (
        await session.execute(
            select(func.count(Defect.id)).where(
                Defect.organization_id == org_id,
                Defect.status == "OPEN",
            )
        )
    ).scalar_one()

    recent_agent_runs = (
        await session.execute(
            select(func.count(AgentRun.id)).where(AgentRun.organization_id == org_id)
        )
    ).scalar_one()

    return {
        "total_projects": len(projects),
        "active_projects": sum(1 for p in projects if p.status == "ACTIVE"),
        "completed_projects": sum(1 for p in projects if p.status == "COMPLETED"),
        "delayed_projects": sum(1 for p in projects if p.health_status == "DELAYED"),
        "at_risk_projects": sum(1 for p in projects if p.health_status == "AT_RISK"),
        "pending_approvals": pending_approvals,
        "open_defects": open_defects,
        "total_agent_runs": recent_agent_runs,
    }


@router.get("/projects", response_model=list[ProjectResponse])
async def list_projects(
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[ProjectResponse]:
    """List projects within the user's authorized organization."""
    enforce_permission(user, PermissionAction.VIEW)
    rows = (
        await session.execute(
            select(Project, Methodology.key)
            .join(Methodology, Project.methodology_id == Methodology.id)
            .where(Project.organization_id == user.organization_id, Project.deleted_at.is_(None))
            .order_by(Project.created_at.desc())
        )
    ).all()
    return [
        ProjectResponse(
            id=proj.id,
            organization_id=proj.organization_id,
            key=proj.key,
            name=proj.name,
            description=proj.description,
            status=proj.status,
            health_status=proj.health_status,
            methodology_key=m_key,
            version=proj.version,
            created_at=proj.created_at,
        )
        for proj, m_key in rows
    ]


@router.post("/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreateRequest,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> ProjectResponse:
    """Create a project workspace and instantiate its methodology workflow atomically."""
    enforce_permission(user, PermissionAction.CREATE)
    if payload.methodology_key not in METHODOLOGY_TEMPLATES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown methodology_key.")

    methodologies = await _ensure_system_methodologies_and_roles(session)
    methodology = methodologies["methodologies"][payload.methodology_key]
    role = methodologies["roles"].get(user.role_key) or next(iter(methodologies["roles"].values()))

    project = Project(
        organization_id=user.organization_id,
        methodology_id=methodology.id,
        key=payload.key.upper(),
        name=payload.name,
        description=payload.description,
    )
    session.add(project)
    await session.flush()

    session.add(
        ProjectMember(
            organization_id=user.organization_id,
            project_id=project.id,
            user_id=user.user_id,
            role_id=role.id,
        )
    )
    await _create_project_workflow(
        session,
        organization_id=user.organization_id,
        project_id=project.id,
        methodology_key=payload.methodology_key,
    )
    session.add(
        ActivityLog(
            organization_id=user.organization_id,
            project_id=project.id,
            actor_user_id=user.user_id,
            action="PROJECT_CREATED",
            summary=f"Created project {project.key} ({project.name}) using {payload.methodology_key}",
        )
    )
    session.add(
        AuditLog(
            organization_id=user.organization_id,
            project_id=project.id,
            actor_user_id=user.user_id,
            action="PROJECT_CREATED",
            resource_type="Project",
            resource_id=str(project.id),
        )
    )
    await session.commit()
    await session.refresh(project)

    return ProjectResponse(
        id=project.id,
        organization_id=project.organization_id,
        key=project.key,
        name=project.name,
        description=project.description,
        status=project.status,
        health_status=project.health_status,
        methodology_key=payload.methodology_key,
        version=project.version,
        created_at=project.created_at,
    )


async def _ensure_system_methodologies_and_roles(session: AsyncSession) -> dict[str, dict[str, Any]]:
    methodologies = await _ensure_methodologies(session)
    roles_rows = (await session.execute(select(Role))).scalars().all()
    roles = {r.key: r for r in roles_rows}
    return {"methodologies": methodologies, "roles": roles}


@router.post("/projects/seed-bookstore", status_code=status.HTTP_201_CREATED)
async def seed_bookstore_reference_project(
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    """Create the Bookstore Management System reference project with connected traceability artifacts."""
    enforce_permission(user, PermissionAction.CREATE)
    data = await _ensure_system_methodologies_and_roles(session)
    methodology = data["methodologies"]["agile_scrum"]

    project = Project(
        organization_id=user.organization_id,
        methodology_id=methodology.id,
        key=f"BMS{uuid.uuid4().hex[:3].upper()}",
        name="Bookstore Management System",
        description="Reference SDLC project: catalog, cart, checkout, orders, inventory, and 7-day returns.",
    )
    session.add(project)
    await session.flush()

    await _create_project_workflow(
        session,
        organization_id=user.organization_id,
        project_id=project.id,
        methodology_key="agile_scrum",
    )

    req_art = Artifact(
        organization_id=user.organization_id,
        project_id=project.id,
        artifact_type="REQUIREMENT",
        sdlc_phase="requirements",
        title="REQ-RET-01: Book Return Policy (7 Days)",
        status="APPROVED",
        owner_user_id=user.user_id,
        content_summary="Customers may return undamaged books within 7 days of delivery.",
    )
    story_art = Artifact(
        organization_id=user.organization_id,
        project_id=project.id,
        artifact_type="USER_STORY",
        sdlc_phase="planning",
        title="US-RET-01: Customer initiates return within 7-day window",
        status="APPROVED",
        owner_user_id=user.user_id,
        content_summary="Validate return eligibility window of 7 days from delivery_date.",
    )
    api_art = Artifact(
        organization_id=user.organization_id,
        project_id=project.id,
        artifact_type="API_SPEC",
        sdlc_phase="architecture",
        title="API-RET-01: POST /orders/{id}/returns eligibility check",
        status="APPROVED",
        owner_user_id=user.user_id,
        content_summary="Reject returns older than 7 days with 422 RETURN_WINDOW_EXPIRED.",
    )
    test_art = Artifact(
        organization_id=user.organization_id,
        project_id=project.id,
        artifact_type="TEST_CASE",
        sdlc_phase="testing",
        title="TC-RET-01: Verify return rejected after day 7",
        status="APPROVED",
        owner_user_id=user.user_id,
        content_summary="Assert day 7 accepted and day 8 rejected.",
    )
    session.add_all([req_art, story_art, api_art, test_art])
    await session.flush()

    for art in (req_art, story_art, api_art, test_art):
        session.add(
            ArtifactVersion(
                organization_id=user.organization_id,
                artifact_id=art.id,
                version_num=1,
                status="APPROVED",
                content_text=art.content_summary or art.title,
                created_by_user_id=user.user_id,
            )
        )

    session.add_all(
        [
            ArtifactRelationship(
                organization_id=user.organization_id,
                project_id=project.id,
                source_artifact_id=req_art.id,
                target_artifact_id=story_art.id,
                relationship_type="DERIVES_TO",
            ),
            ArtifactRelationship(
                organization_id=user.organization_id,
                project_id=project.id,
                source_artifact_id=story_art.id,
                target_artifact_id=api_art.id,
                relationship_type="SPECIFIES",
            ),
            ArtifactRelationship(
                organization_id=user.organization_id,
                project_id=project.id,
                source_artifact_id=api_art.id,
                target_artifact_id=test_art.id,
                relationship_type="VERIFIED_BY",
            ),
        ]
    )

    req = Requirement(
        organization_id=user.organization_id,
        project_id=project.id,
        code="REQ-RET-01",
        title="Book Return Policy",
        description="Customers can return books within 7 days of delivery.",
        req_type="FUNCTIONAL",
        status="APPROVED",
        artifact_id=req_art.id,
        created_by=user.user_id,
    )
    epic = Epic(
        organization_id=user.organization_id,
        project_id=project.id,
        code="EP-01",
        title="Orders & Returns Management",
    )
    sprint = Sprint(
        organization_id=user.organization_id,
        project_id=project.id,
        name="Sprint 1 - Core Bookstore",
        status="ACTIVE",
    )
    session.add_all([req, epic, sprint])
    await session.flush()

    story = UserStory(
        organization_id=user.organization_id,
        project_id=project.id,
        epic_id=epic.id,
        requirement_id=req.id,
        sprint_id=sprint.id,
        code="US-RET-01",
        title="Customer return request within 7 days",
        description="As a customer, I want to request a book return within 7 days of delivery.",
        acceptance_criteria=["Window equals 7 days", "Inventory increments on return approval"],
        story_points=5,
    )
    session.add(story)
    await session.flush()

    session.add(
        Task(
            organization_id=user.organization_id,
            project_id=project.id,
            story_id=story.id,
            sprint_id=sprint.id,
            assignee_id=user.user_id,
            code="TSK-RET-01",
            title="Implement return eligibility service (7 days)",
            estimated_hours=6,
        )
    )
    session.add(
        TestCase(
            organization_id=user.organization_id,
            project_id=project.id,
            requirement_id=req.id,
            code="TC-RET-01",
            title="Return policy boundary test (day 7 vs day 8)",
            expected_result="Day 7 allowed; Day 8 returns 422",
        )
    )
    await session.commit()
    return {
        "project_id": str(project.id),
        "project_key": project.key,
        "root_artifact_id": str(req_art.id),
    }
