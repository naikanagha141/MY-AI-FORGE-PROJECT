"""Pydantic schemas for health, readiness, and system info endpoints."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class LivenessResponse(BaseModel):
    status: str
    service: str


class ReadinessResponse(BaseModel):
    status: str
    dependencies: dict[str, dict[str, Any]]


class SystemInfoResponse(BaseModel):
    app_name: str
    environment: str
    api_version: str
    architecture: str
    concurrency_controls: list[str]
    modules: list[str]
