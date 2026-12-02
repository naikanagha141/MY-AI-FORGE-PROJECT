"""In-process asyncio EventBus for Server-Sent Events (replaces Redis Pub/Sub locally)."""

from __future__ import annotations

import asyncio
import json
from collections import defaultdict
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any


class OrgEventBus:
    """Per-organization bounded asyncio Pub/Sub for SSE cache invalidation."""

    def __init__(self, max_queue_size: int = 100) -> None:
        self._max_queue_size = max_queue_size
        self._subscribers: dict[str, set[asyncio.Queue[str]]] = defaultdict(set)

    @asynccontextmanager
    async def subscribe(self, org_id: str) -> AsyncIterator[asyncio.Queue[str]]:
        queue: asyncio.Queue[str] = asyncio.Queue(maxsize=self._max_queue_size)
        self._subscribers[org_id].add(queue)
        try:
            yield queue
        finally:
            self._subscribers[org_id].discard(queue)
            if not self._subscribers[org_id]:
                self._subscribers.pop(org_id, None)

    async def publish(self, org_id: str, event_type: str, payload: dict[str, Any] | None = None) -> int:
        """Broadcast an invalidation message to active subscribers without blocking slow clients."""
        message = json.dumps({"event_type": event_type, "payload": payload or {}})
        delivered = 0
        for queue in list(self._subscribers.get(org_id, ())):
            if queue.full():
                try:
                    queue.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            try:
                queue.put_nowait(message)
                delivered += 1
            except asyncio.QueueFull:
                pass
        return delivered


event_bus = OrgEventBus()
