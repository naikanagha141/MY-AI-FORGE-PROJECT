"""Health and dependency readiness endpoints (PostgreSQL + Local Storage + Worker)."""

from __future__ import annotations

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.database import db_manager
from app.core.job_queue import outbox_worker
from app.core.storage import LocalFileStorage
from app.schemas.system import LivenessResponse, ReadinessResponse

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live", response_model=LivenessResponse)
async def liveness() -> LivenessResponse:
    """Process liveness probe (does not depend on external stores)."""
    return LivenessResponse(status="alive", service="ai-forge-api")


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"model": ReadinessResponse}},
)
async def readiness() -> JSONResponse:
    """Readiness probe verifying PostgreSQL (SELECT 1), local atomic storage, and outbox worker."""
    pg_status = await db_manager.ping()
    storage_status = LocalFileStorage(get_settings().local_storage_root).check_writable()
    worker_status = {"status": "up" if outbox_worker.is_running else "stopped"}

    all_up = pg_status.get("status") == "up" and storage_status.get("status") == "up"
    body = ReadinessResponse(
        status="ready" if all_up else "degraded",
        dependencies={
            "postgres": pg_status,
            "local_storage": storage_status,
            "outbox_worker": worker_status,
        },
    )
    return JSONResponse(
        status_code=status.HTTP_200_OK if all_up else status.HTTP_503_SERVICE_UNAVAILABLE,
        content=body.model_dump(),
    )
