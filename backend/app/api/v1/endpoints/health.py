"""Health and dependency readiness endpoints (PostgreSQL + Redis)."""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.core.database import db_manager
from app.core.redis import redis_manager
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
    """Readiness probe verifying PostgreSQL (SELECT 1) and Redis (PING) connectivity."""
    pg_status, redis_status = await asyncio.gather(
        db_manager.ping(),
        redis_manager.ping(),
    )
    all_up = pg_status.get("status") == "up" and redis_status.get("status") == "up"
    body = ReadinessResponse(
        status="ready" if all_up else "degraded",
        dependencies={
            "postgres": pg_status,
            "redis": redis_status,
        },
    )
    return JSONResponse(
        status_code=status.HTTP_200_OK if all_up else status.HTTP_503_SERVICE_UNAVAILABLE,
        content=body.model_dump(),
    )
