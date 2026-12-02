"""Planning endpoints: Requirements, Epics, User Stories, Tasks, Kanban, and Sprints."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.concurrency import assert_expected_version
from app.core.database import get_db_session
from app.core.deps import CurrentUserContext, enforce_permission, get_current_user
from app.core.security import PermissionAction
from app.models.planning import Requirement, Task
from app.schemas.domain import (
    RequirementCreateRequest,
    TaskCreateRequest,
    TaskStatusUpdateRequest,
)

router = APIRouter(prefix="/projects/{project_id}", tags=["planning"])


@router.get("/requirements")
async def list_requirements(
    project_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[dict[str, object]]:
    enforce_permission(user, PermissionAction.VIEW)
    rows = (
        await session.execute(
            select(Requirement).where(
                Requirement.organization_id == user.organization_id,
                Requirement.project_id == project_id,
            )
        )
    ).scalars().all()
    return [
        {
            "id": str(r.id),
            "code": r.code,
            "title": r.title,
            "description": r.description,
            "req_type": r.req_type,
            "priority": r.priority,
            "status": r.status,
            "version": r.version,
        }
        for r in rows
    ]


@router.post("/requirements", status_code=status.HTTP_201_CREATED)
async def create_requirement(
    project_id: UUID,
    payload: RequirementCreateRequest,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    enforce_permission(user, PermissionAction.CREATE)
    req = Requirement(
        organization_id=user.organization_id,
        project_id=project_id,
        code=payload.code,
        title=payload.title,
        description=payload.description,
        req_type=payload.req_type,
        priority=payload.priority,
        created_by=user.user_id,
    )
    session.add(req)
    await session.commit()
    await session.refresh(req)
    return {"id": str(req.id), "code": req.code, "status": req.status, "version": req.version}


@router.get("/tasks")
async def list_tasks(
    project_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[dict[str, object]]:
    enforce_permission(user, PermissionAction.VIEW)
    rows = (
        await session.execute(
            select(Task).where(
                Task.organization_id == user.organization_id,
                Task.project_id == project_id,
            )
        )
    ).scalars().all()
    return [
        {
            "id": str(t.id),
            "code": t.code,
            "title": t.title,
            "task_type": t.task_type,
            "priority": t.priority,
            "status": t.status,
            "estimated_hours": t.estimated_hours,
            "version": t.version,
        }
        for t in rows
    ]


@router.post("/tasks", status_code=status.HTTP_201_CREATED)
async def create_task(
    project_id: UUID,
    payload: TaskCreateRequest,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    enforce_permission(user, PermissionAction.CREATE)
    task = Task(
        organization_id=user.organization_id,
        project_id=project_id,
        story_id=payload.story_id,
        sprint_id=payload.sprint_id,
        code=payload.code,
        title=payload.title,
        description=payload.description,
        task_type=payload.task_type,
        priority=payload.priority,
        estimated_hours=payload.estimated_hours,
    )
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return {"id": str(task.id), "code": task.code, "status": task.status, "version": task.version}


@router.patch("/tasks/{task_id}/status")
async def update_task_status(
    project_id: UUID,
    task_id: UUID,
    payload: TaskStatusUpdateRequest,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    """Move a Kanban task with Optimistic Concurrency Control (raises 409 on stale drag)."""
    enforce_permission(user, PermissionAction.EDIT)
    task = (
        await session.execute(
            select(Task)
            .where(
                Task.id == task_id,
                Task.project_id == project_id,
                Task.organization_id == user.organization_id,
            )
            .with_for_update()
        )
    ).scalar_one_or_none()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found.")

    assert_expected_version(
        resource_type="Task",
        resource_id=str(task.id),
        expected_version=payload.expected_version,
        actual_version=task.version,
    )
    task.status = payload.status
    task.version += 1
    await session.commit()
    return {"id": str(task.id), "status": task.status, "version": task.version}
