"""Async SQLAlchemy 2.0 database engine, session lifecycle, and base mixins."""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Integer, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.core.config import Settings, get_settings


class Base(DeclarativeBase):
    """Declarative base for all AI-FORGE relational and pgvector models."""


class UUIDPrimaryKeyMixin:
    """UUID primary key mixin."""

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )


class TimestampMixin:
    """UTC creation and modification timestamps."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class VersionMixin:
    """Optimistic Concurrency Control (OCC) version counter."""

    version: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )


class DatabaseManager:
    """Manages a single AsyncEngine and per-request AsyncSession factory."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._engine: AsyncEngine | None = None
        self._session_factory: async_sessionmaker[AsyncSession] | None = None

    def init(self) -> None:
        """Create the async engine and session maker if not already initialized."""
        if self._engine is not None:
            return
        self._engine = create_async_engine(
            self._settings.database_url,
            echo=self._settings.db_echo,
            pool_size=self._settings.db_pool_size,
            max_overflow=self._settings.db_max_overflow,
            pool_pre_ping=True,
        )
        self._session_factory = async_sessionmaker(
            bind=self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )

    @property
    def engine(self) -> AsyncEngine:
        if self._engine is None:
            self.init()
        assert self._engine is not None
        return self._engine

    @property
    def session_factory(self) -> async_sessionmaker[AsyncSession]:
        if self._session_factory is None:
            self.init()
        assert self._session_factory is not None
        return self._session_factory

    async def dispose(self) -> None:
        """Close all pooled database connections gracefully."""
        if self._engine is not None:
            await self._engine.dispose()
            self._engine = None
            self._session_factory = None

    async def ping(self) -> dict[str, Any]:
        """Verify PostgreSQL connectivity via SELECT 1."""
        try:
            async with self.session_factory() as session:
                result = await session.execute(text("SELECT 1"))
                value = result.scalar_one()
                return {"status": "up", "select_1": value}
        except Exception as exc:  # noqa: BLE001
            return {"status": "down", "error": type(exc).__name__}


db_manager = DatabaseManager()


async def get_db_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency yielding one isolated AsyncSession per request."""
    async with db_manager.session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
