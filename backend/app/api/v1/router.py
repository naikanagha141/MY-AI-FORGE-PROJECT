"""API v1 router aggregating all versioned endpoint modules."""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    engineering,
    events,
    governance,
    health,
    intelligence,
    planning,
    projects,
    system,
)
from app.integrations import github

api_v1_router = APIRouter()
api_v1_router.include_router(health.router)
api_v1_router.include_router(system.router)
api_v1_router.include_router(auth.router)
api_v1_router.include_router(projects.router)
api_v1_router.include_router(planning.router)
api_v1_router.include_router(governance.router)
api_v1_router.include_router(intelligence.router)
api_v1_router.include_router(engineering.router)
api_v1_router.include_router(events.router)
api_v1_router.include_router(github.router)
