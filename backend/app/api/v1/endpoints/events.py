"""Notifications and Server-Sent Events (SSE) real-time invalidation stream."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.core.deps import CurrentUserContext, get_current_user
from app.core.event_bus import event_bus
from app.models.governance import Notification

router = APIRouter(tags=["events"])


@router.get("/notifications")
async def list_notifications(
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[dict[str, object]]:
    """Return user notifications (never exposes secrets)."""
    rows = (
        await session.execute(
            select(Notification)
            .where(
                Notification.organization_id == user.organization_id,
                Notification.user_id == user.user_id,
            )
            .order_by(Notification.created_at.desc())
            .limit(50)
        )
    ).scalars().all()
    return [
        {
            "id": str(n.id),
            "event_type": n.event_type,
            "title": n.title,
            "body": n.body,
            "link_path": n.link_path,
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat(),
        }
        for n in rows
    ]


@router.post("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, bool]:
    await session.execute(
        update(Notification)
        .where(Notification.id == notification_id, Notification.user_id == user.user_id)
        .values(is_read=True)
    )
    await session.commit()
    return {"ok": True}


@router.get("/events/stream")
async def sse_event_stream(user: CurrentUserContext = Depends(get_current_user)) -> StreamingResponse:
    """Real-time Server-Sent Events stream backed by in-process asyncio OrgEventBus."""
    org_key = str(user.organization_id)

    async def event_generator() -> AsyncIterator[str]:
        yield f"event: connected\ndata: {json.dumps({'org_id': org_key})}\n\n"
        async with event_bus.subscribe(org_key) as queue:
            while True:
                try:
                    msg = await asyncio.wait_for(queue.get(), timeout=15.0)
                    yield f"event: invalidation\ndata: {msg}\n\n"
                except TimeoutError:
                    yield ": keepalive\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
