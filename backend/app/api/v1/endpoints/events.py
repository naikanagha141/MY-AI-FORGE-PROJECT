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
from app.core.redis import redis_manager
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
    """Real-time Server-Sent Events stream backed by Redis Pub/Sub for TanStack Query invalidation."""
    channel_name = f"aiforge:events:{user.organization_id}"

    async def event_generator() -> AsyncIterator[str]:
        yield f"event: connected\ndata: {json.dumps({'org_id': str(user.organization_id)})}\n\n"
        try:
            pubsub = redis_manager.client.pubsub()
            await pubsub.subscribe(channel_name)
            try:
                while True:
                    message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=15.0)
                    if message and message.get("data"):
                        yield f"event: invalidation\ndata: {message['data']}\n\n"
                    else:
                        yield ": keepalive\n\n"
                    await asyncio.sleep(0.2)
            finally:
                await pubsub.unsubscribe(channel_name)
                await pubsub.aclose()
        except Exception:  # noqa: BLE001
            yield f"event: degraded\ndata: {json.dumps({'reason': 'redis_unavailable'})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
