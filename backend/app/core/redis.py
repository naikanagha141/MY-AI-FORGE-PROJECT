"""Async Redis manager with connectivity probe and token-safe distributed locks."""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from redis.asyncio import Redis

from app.core.concurrency import ConflictError
from app.core.config import Settings, get_settings

# Release lock only if the stored value matches our owner token (prevents deleting a renewed lock).
_RELEASE_LOCK_LUA = """
if redis.call("get", KEYS[1]) == ARGV[1] then
    return redis.call("del", KEYS[1])
else
    return 0
end
"""


class RedisManager:
    """Manages the async Redis client lifecycle."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._client: Redis | None = None

    def init(self) -> None:
        if self._client is None:
            self._client = Redis.from_url(
                self._settings.redis_url,
                encoding="utf-8",
                decode_responses=True,
                socket_connect_timeout=2.0,
                socket_timeout=2.0,
            )

    @property
    def client(self) -> Redis:
        if self._client is None:
            self.init()
        assert self._client is not None
        return self._client

    async def close(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def ping(self) -> dict[str, Any]:
        """Verify Redis connectivity via PING."""
        try:
            pong = await self.client.ping()
            return {"status": "up" if pong else "down", "pong": bool(pong)}
        except Exception as exc:  # noqa: BLE001
            return {"status": "down", "error": type(exc).__name__}


redis_manager = RedisManager()


@asynccontextmanager
async def acquire_distributed_lock(
    key: str,
    *,
    ttl_ms: int = 10_000,
    redis_client: Redis | None = None,
) -> AsyncIterator[str]:
    """Acquire an atomic Redis SET NX PX lock; raises ConflictError if already locked."""
    client = redis_client or redis_manager.client
    token = uuid.uuid4().hex
    lock_key = f"aiforge:lock:{key}"
    acquired = await client.set(lock_key, token, nx=True, px=ttl_ms)
    if not acquired:
        raise ConflictError(
            f"Operation '{key}' is already in progress.",
            resource_type="distributed_lock",
            resource_id=key,
        )
    try:
        yield token
    finally:
        await client.eval(_RELEASE_LOCK_LUA, 1, lock_key, token)
