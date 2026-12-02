"""Taskiq async background job broker and worker tasks."""

from __future__ import annotations

from taskiq_redis import ListQueueBroker, RedisAsyncResultBackend

from app.core.config import get_settings

_settings = get_settings()

result_backend: RedisAsyncResultBackend[object] = RedisAsyncResultBackend(
    redis_url=_settings.redis_url,
)

broker = ListQueueBroker(
    url=_settings.redis_url,
).with_result_backend(result_backend)


@broker.task
async def ping_worker() -> dict[str, str]:
    """Lightweight worker health verification task."""
    return {"status": "ok", "worker": "taskiq"}
