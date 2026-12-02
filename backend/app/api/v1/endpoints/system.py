"""Non-sensitive system capability endpoint."""

from __future__ import annotations

from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.system import SystemInfoResponse

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/info", response_model=SystemInfoResponse)
async def system_info() -> SystemInfoResponse:
    """Return non-sensitive platform architecture and module status."""
    settings = get_settings()
    return SystemInfoResponse(
        app_name=settings.app_name,
        environment=settings.app_env,
        api_version="v1",
        architecture="native-windows-modular-monolith",
        concurrency_controls=[
            "postgresql-optimistic-locking-version",
            "postgresql-select-for-update",
            "postgresql-skip-locked-outbox-queue",
            "postgresql-advisory-xact-locks",
            "per-request-async-session",
            "atomic-local-file-storage",
            "in-process-asyncio-sse-eventbus",
        ],
        modules=[
            "core",
            "models",
            "schemas",
            "repositories",
            "services",
            "workflows",
            "agents",
            "orchestration",
            "rag",
            "ml",
            "integrations",
        ],
    )
