"""QA Testing, Defects, Security Findings, DevOps Releases, and Real SQL Analytics."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.core.deps import CurrentUserContext, enforce_permission, get_current_user
from app.core.security import PermissionAction
from app.models.extended import Defect, ModelRun, Release, SecurityFinding, TestCase
from app.models.governance import ActivityLog, ApprovalRequest

router = APIRouter(prefix="/projects/{project_id}", tags=["engineering"])


@router.get("/testing")
async def list_testing_overview(
    project_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    enforce_permission(user, PermissionAction.VIEW)
    cases = (
        await session.execute(
            select(TestCase).where(
                TestCase.organization_id == user.organization_id,
                TestCase.project_id == project_id,
            )
        )
    ).scalars().all()
    defects = (
        await session.execute(
            select(Defect).where(
                Defect.organization_id == user.organization_id,
                Defect.project_id == project_id,
            )
        )
    ).scalars().all()
    return {
        "test_cases": [
            {
                "id": str(c.id),
                "code": c.code,
                "title": c.title,
                "test_type": c.test_type,
                "last_status": c.last_status,
            }
            for c in cases
        ],
        "defects": [
            {"id": str(d.id), "title": d.title, "severity": d.severity, "status": d.status}
            for d in defects
        ],
    }


@router.get("/security")
async def list_security_findings(
    project_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[dict[str, object]]:
    enforce_permission(user, PermissionAction.VIEW)
    rows = (
        await session.execute(
            select(SecurityFinding).where(
                SecurityFinding.organization_id == user.organization_id,
                SecurityFinding.project_id == project_id,
            )
        )
    ).scalars().all()
    return [
        {
            "id": str(f.id),
            "title": f.title,
            "severity": f.severity,
            "category": f.category,
            "status": f.status,
            "remediation": f.remediation,
        }
        for f in rows
    ]


@router.get("/releases")
async def list_releases(
    project_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[dict[str, object]]:
    enforce_permission(user, PermissionAction.VIEW)
    rows = (
        await session.execute(
            select(Release).where(
                Release.organization_id == user.organization_id,
                Release.project_id == project_id,
            )
        )
    ).scalars().all()
    return [
        {
            "id": str(r.id),
            "version_tag": r.version_tag,
            "status": r.status,
            "release_notes": r.release_notes,
            "rollback_plan": r.rollback_plan,
        }
        for r in rows
    ]


@router.post("/releases/{release_id}/deploy")
async def deploy_release(
    project_id: UUID,
    release_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    """Execute sensitive release deployment only for authorized roles and non-blocked releases."""
    enforce_permission(user, PermissionAction.EXECUTE_SENSITIVE)
    rel = (
        await session.execute(
            select(Release)
            .where(
                Release.id == release_id,
                Release.project_id == project_id,
                Release.organization_id == user.organization_id,
            )
            .with_for_update()
        )
    ).scalar_one_or_none()
    if rel is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Release not found.")
    if rel.status != "APPROVED":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Release must be APPROVED before deployment.",
        )
    rel.status = "DEPLOYED"
    rel.approved_by_user_id = user.user_id
    rel.version += 1
    await session.commit()
    return {"id": str(rel.id), "status": rel.status, "version_tag": rel.version_tag}


@router.get("/analytics")
async def project_analytics(
    project_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    """Compute real database counts for project health, approvals, and model usage."""
    enforce_permission(user, PermissionAction.VIEW)
    pending_approvals = (
        await session.execute(
            select(func.count(ApprovalRequest.id)).where(
                ApprovalRequest.project_id == project_id, ApprovalRequest.status == "PENDING"
            )
        )
    ).scalar_one()
    model_runs_count = (
        await session.execute(
            select(func.count(ModelRun.id)).where(ModelRun.project_id == project_id)
        )
    ).scalar_one()
    activities = (
        await session.execute(
            select(ActivityLog)
            .where(ActivityLog.project_id == project_id)
            .order_by(ActivityLog.created_at.desc())
            .limit(25)
        )
    ).scalars().all()
    return {
        "pending_approvals": pending_approvals,
        "model_runs_count": model_runs_count,
        "recent_activity": [
            {
                "action": a.action,
                "summary": a.summary,
                "actor_agent": a.actor_agent,
                "created_at": a.created_at.isoformat(),
            }
            for a in activities
        ],
    }
