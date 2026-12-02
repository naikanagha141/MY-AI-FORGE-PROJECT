"""Transactional Outbox helper ensuring events only dispatch after DB commit."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.foundation import OutboxEvent


async def enqueue_outbox_event(
    session: AsyncSession,
    *,
    event_type: str,
    payload: dict[str, Any],
    idempotency_key: str | None = None,
    organization_id: uuid.UUID | None = None,
    project_id: uuid.UUID | None = None,
) -> OutboxEvent:
    """Insert an outbox event inside the caller's uncommitted AsyncSession."""
    event = OutboxEvent(
        organization_id=organization_id,
        project_id=project_id,
        event_type=event_type,
        idempotency_key=idempotency_key or uuid.uuid4().hex,
        payload=payload,
        status="PENDING",
    )
    session.add(event)
    return event
