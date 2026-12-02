"""Domain Pydantic v2 schemas for Auth, Projects, Workflows, Artifacts, Approvals, and AI."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    full_name: str = Field(min_length=2, max_length=160)
    password: str = Field(min_length=8, max_length=128)
    organization_name: str = Field(min_length=2, max_length=160)


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user_id: UUID
    organization_id: UUID
    role_key: str


class ProjectCreateRequest(BaseModel):
    key: str = Field(min_length=2, max_length=16)
    name: str = Field(min_length=2, max_length=160)
    description: str | None = None
    methodology_key: str = "agile_scrum"


class ProjectResponse(BaseModel):
    id: UUID
    organization_id: UUID
    key: str
    name: str
    description: str | None
    status: str
    health_status: str
    methodology_key: str
    version: int
    created_at: datetime


class RequirementCreateRequest(BaseModel):
    code: str = Field(min_length=2, max_length=32)
    title: str = Field(min_length=3, max_length=240)
    description: str = Field(min_length=5)
    req_type: str = "FUNCTIONAL"
    priority: str = "MEDIUM"


class TaskCreateRequest(BaseModel):
    code: str = Field(min_length=2, max_length=32)
    title: str = Field(min_length=3, max_length=240)
    description: str | None = None
    story_id: UUID | None = None
    sprint_id: UUID | None = None
    task_type: str = "ENGINEERING"
    priority: str = "MEDIUM"
    estimated_hours: int | None = None


class TaskStatusUpdateRequest(BaseModel):
    status: str
    expected_version: int


class ArtifactCreateRequest(BaseModel):
    artifact_type: str
    sdlc_phase: str
    title: str = Field(min_length=3, max_length=240)
    content_text: str
    content_payload: dict[str, Any] = Field(default_factory=dict)


class ArtifactRevisionRequest(BaseModel):
    title: str
    proposed_content: str
    rationale: str = ""
    expected_version: int


class ApprovalDecisionRequest(BaseModel):
    decision: str  # APPROVED | EDITED_AND_APPROVED | REJECTED | REVISION_REQUESTED
    expected_version: int
    comments: str | None = None
    edited_content: str | None = None


class AgentRunRequest(BaseModel):
    prompt: str = Field(min_length=3)
    model_provider: str = "auto"
    model_name: str | None = None
    sdlc_phase: str | None = None


class RAGQueryRequest(BaseModel):
    query: str = Field(min_length=2)
    top_k: int = Field(default=5, ge=1, le=20)
