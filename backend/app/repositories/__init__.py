"""Base async repository with tenant-scoped query & optimistic locking helpers."""

from __future__ import annotations

from typing import Generic, TypeVar
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.concurrency import ConflictError
from app.core.database import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    """Generic async repository enforcing explicit per-call AsyncSession usage."""

    def __init__(self, session: AsyncSession, model: type[ModelT]) -> None:
        self.session = session
        self.model = model

    async def get_by_id(self, entity_id: UUID) -> ModelT | None:
        stmt = select(self.model).where(getattr(self.model, "id") == entity_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_for_update(self, entity_id: UUID, *, expected_version: int | None = None) -> ModelT | None:
        """Acquire a PostgreSQL row-level lock (FOR UPDATE) and verify OCC version."""
        stmt = (
            select(self.model)
            .where(getattr(self.model, "id") == entity_id)
            .with_for_update()
        )
        result = await self.session.execute(stmt)
        entity = result.scalar_one_or_none()
        if entity is not None and expected_version is not None:
            actual_version = getattr(entity, "version", None)
            if actual_version is not None and actual_version != expected_version:
                raise ConflictError(
                    f"{self.model.__name__} '{entity_id}' was modified concurrently.",
                    resource_type=self.model.__name__,
                    resource_id=str(entity_id),
                    expected_version=expected_version,
                    actual_version=actual_version,
                )
        return entity
