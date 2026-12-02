"""GitHub integration: HMAC-SHA256 webhook verification, repo linking, and idempotent event storage."""

from __future__ import annotations

import os
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.core.deps import CurrentUserContext, enforce_permission, get_current_user
from app.core.security import PermissionAction
from app.integrations.github_verify import verify_github_signature
from app.models.extended import GitHubConnection, GitHubWebhookEvent

router = APIRouter(tags=["github"])


@router.get("/projects/{project_id}/github")
async def list_repo_connections(
    project_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[dict[str, object]]:
    enforce_permission(user, PermissionAction.VIEW)
    rows = (
        await session.execute(
            select(GitHubConnection).where(
                GitHubConnection.organization_id == user.organization_id,
                GitHubConnection.project_id == project_id,
            )
        )
    ).scalars().all()
    return [
        {
            "id": str(c.id),
            "repo_full_name": c.repo_full_name,
            "default_branch": c.default_branch,
            "is_active": c.is_active,
        }
        for c in rows
    ]


@router.post("/projects/{project_id}/github/connect", status_code=status.HTTP_201_CREATED)
async def connect_repository(
    project_id: UUID,
    repo_full_name: str,
    default_branch: str = "main",
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, str]:
    enforce_permission(user, PermissionAction.MANAGE_ACCESS)
    conn = GitHubConnection(
        organization_id=user.organization_id,
        project_id=project_id,
        repo_full_name=repo_full_name,
        default_branch=default_branch,
    )
    session.add(conn)
    await session.commit()
    return {"id": str(conn.id), "repo_full_name": conn.repo_full_name}


@router.post("/integrations/github/webhook")
async def github_webhook(
    request: Request,
    x_github_event: str = Header(default="ping"),
    x_github_delivery: str = Header(default=""),
    x_hub_signature_256: str | None = Header(default=None),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    """Verify GitHub HMAC signature and store webhook event idempotently by delivery_id."""
    secret = os.getenv("GITHUB_WEBHOOK_SECRET", "")
    body = await request.body()
    if not verify_github_signature(secret, body, x_hub_signature_256):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid webhook signature.")

    if not x_github_delivery:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing X-GitHub-Delivery.")

    existing = (
        await session.execute(
            select(GitHubWebhookEvent).where(GitHubWebhookEvent.delivery_id == x_github_delivery)
        )
    ).scalar_one_or_none()
    if existing is not None:
        return {"status": "duplicate_ignored", "delivery_id": x_github_delivery}

    payload = await request.json()
    repo_name = payload.get("repository", {}).get("full_name") if isinstance(payload, dict) else None
    event = GitHubWebhookEvent(
        delivery_id=x_github_delivery,
        event_name=x_github_event,
        repo_full_name=repo_name,
        payload=payload if isinstance(payload, dict) else {},
    )
    session.add(event)
    await session.commit()
    return {"status": "accepted", "delivery_id": x_github_delivery, "event": x_github_event}
