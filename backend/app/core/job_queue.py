"""PostgreSQL FOR UPDATE SKIP LOCKED background outbox worker (replaces Redis + Celery/Taskiq)."""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import db_manager
from app.core.event_bus import event_bus
from app.models.foundation import OutboxEvent

logger = logging.getLogger("aiforge.worker")


async def process_outbox_batch(session: AsyncSession, *, batch_size: int = 20) -> int:
    """Claim and process due outbox events atomically using FOR UPDATE SKIP LOCKED."""
    now = datetime.now(UTC)
    stmt = (
        select(OutboxEvent)
        .where(
            OutboxEvent.status.in_(("PENDING", "RETRY")),
            OutboxEvent.next_attempt_at <= now,
        )
        .order_by(OutboxEvent.created_at.asc())
        .limit(batch_size)
        .with_for_update(skip_locked=True)
    )
    events = (await session.execute(stmt)).scalars().all()
    if not events:
        return 0

    for ev in events:
        try:
            if ev.organization_id is not None:
                await event_bus.publish(
                    str(ev.organization_id),
                    ev.event_type,
                    {"event_id": str(ev.id), **ev.payload},
                )
            ev.status = "DONE"
            ev.processed_at = datetime.now(UTC)
        except Exception as exc:  # noqa: BLE001
            ev.attempts += 1
            if ev.attempts >= 5:
                ev.status = "FAILED"
            else:
                ev.status = "RETRY"
                backoff = min(300, 2**ev.attempts)
                ev.next_attempt_at = datetime.now(UTC) + timedelta(seconds=backoff)
            logger.warning("Outbox event %s failed (attempt %d): %s", ev.id, ev.attempts, exc)

    await session.commit()
    return len(events)


class BackgroundOutboxWorker:
    """Lightweight asyncio worker running inside the modular monolith lifespan."""

    def __init__(self, poll_interval_seconds: float = 1.5) -> None:
        self.poll_interval_seconds = poll_interval_seconds
        self._task: asyncio.Task[None] | None = None
        self._stop_event = asyncio.Event()

    @property
    def is_running(self) -> bool:
        return self._task is not None and not self._task.done()

    def start(self) -> None:
        if self._task is None or self._task.done():
            self._stop_event.clear()
            self._task = asyncio.create_task(self._run_loop(), name="aiforge-outbox-worker")

    async def stop(self) -> None:
        self._stop_event.set()
        if self._task is not None:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None

    async def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                async with db_manager.session_factory() as session:
                    processed = await process_outbox_batch(session)
                if processed == 0:
                    await asyncio.sleep(self.poll_interval_seconds)
            except asyncio.CancelledError:
                raise
            except Exception as exc:  # noqa: BLE001
                logger.debug("Outbox worker idle/waiting for DB: %s", type(exc).__name__)
                await asyncio.sleep(self.poll_interval_seconds * 2)


outbox_worker = BackgroundOutboxWorker()
