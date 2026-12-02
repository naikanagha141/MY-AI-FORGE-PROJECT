"""PostgreSQL transactional advisory locks (replaces Redis distributed locks)."""

from __future__ import annotations

import hashlib

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


def advisory_lock_key(resource: str) -> int:
    """Derive a deterministic signed 64-bit integer key for PostgreSQL pg_advisory_xact_lock."""
    digest = hashlib.sha256(resource.encode("utf-8")).digest()
    unsigned = int.from_bytes(digest[:8], byteorder="big", signed=False)
    return unsigned - (1 << 63)


async def acquire_pg_advisory_lock(session: AsyncSession, resource: str) -> int:
    """Acquire a transaction-scoped advisory lock that auto-releases on commit/rollback."""
    key = advisory_lock_key(resource)
    await session.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": key})
    return key
