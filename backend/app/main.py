"""FastAPI application entry point with lifespan DB pool and native outbox worker."""

from __future__ import annotations

import logging
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_v1_router
from app.core.concurrency import ConflictError
from app.core.config import get_settings
from app.core.database import db_manager
from app.core.job_queue import outbox_worker
from app.core.logging import configure_logging, request_id_ctx

logger = logging.getLogger("aiforge.api")


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize and cleanly dispose PostgreSQL pool and in-process SKIP LOCKED outbox worker."""
    settings = get_settings()
    configure_logging(debug=settings.app_debug)
    db_manager.init()
    outbox_worker.start()
    logger.info("AI-FORGE backend started (env=%s)", settings.app_env)
    try:
        yield
    finally:
        await outbox_worker.stop()
        await db_manager.dispose()
        logger.info("AI-FORGE backend stopped cleanly")


def create_app() -> FastAPI:
    """Construct and configure the FastAPI application."""
    settings = get_settings()

    application = FastAPI(
        title=f"{settings.app_name} API",
        version="0.1.0",
        docs_url="/docs" if settings.app_debug else None,
        redoc_url="/redoc" if settings.app_debug else None,
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.middleware("http")
    async def attach_request_id(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        req_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
        token = request_id_ctx.set(req_id)
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = req_id
            return response
        finally:
            request_id_ctx.reset(token)

    @application.exception_handler(ConflictError)
    async def handle_conflict_error(_request: Request, exc: ConflictError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=exc.to_detail(),
        )

    application.include_router(api_v1_router, prefix=settings.api_v1_prefix)
    return application


app = create_app()
