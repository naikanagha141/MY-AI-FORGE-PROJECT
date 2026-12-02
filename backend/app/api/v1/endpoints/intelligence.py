"""AI Agents, Model Router, Permission-Aware RAG, ML Intelligence, and Change Impact APIs."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.registry import SPECIALIST_AGENTS
from app.core.database import get_db_session
from app.core.deps import CurrentUserContext, enforce_permission, get_current_user
from app.core.rbac import ROLE_PERMISSIONS
from app.core.security import PermissionAction
from app.models.extended import AgentRun, Document, DocumentChunk, MLEvaluationRun
from app.orchestration.model_router import ModelRouter
from app.orchestration.orchestrator import execute_agent_with_approval_proposal
from app.rag.pipeline import chunk_text, retrieve_authorized_chunks
from app.schemas.domain import AgentRunRequest, RAGQueryRequest
from app.services.impact import compute_project_impact_report

router = APIRouter(tags=["intelligence"])


@router.get("/agents")
async def list_specialist_agents() -> list[dict[str, object]]:
    """List all 9 specialist SDLC agents."""
    return [
        {
            "key": spec.key,
            "name": spec.name,
            "sdlc_phase": spec.sdlc_phase,
            "target_artifact_type": spec.target_artifact_type,
            "requires_human_approval": spec.requires_human_approval,
        }
        for spec in SPECIALIST_AGENTS.values()
    ]


@router.get("/models/availability")
async def model_availability(
    user: CurrentUserContext = Depends(get_current_user),
) -> dict[str, bool]:
    enforce_permission(user, PermissionAction.VIEW)
    return await ModelRouter().list_availability()


@router.post("/projects/{project_id}/agents/{agent_key}/run")
async def run_specialist_agent(
    project_id: UUID,
    agent_key: str,
    payload: AgentRunRequest,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    enforce_permission(user, PermissionAction.CREATE)
    if agent_key not in SPECIALIST_AGENTS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown specialist agent.")

    allowed_perms = {p.value for p in ROLE_PERMISSIONS.get(user.role_key, set())}
    rag_chunks = await retrieve_authorized_chunks(
        session,
        organization_id=user.organization_id,
        project_id=project_id,
        query_embedding=None,
        allowed_permissions=allowed_perms,
        top_k=5,
    )
    return await execute_agent_with_approval_proposal(
        session,
        organization_id=user.organization_id,
        project_id=project_id,
        user_id=user.user_id,
        agent_key=agent_key,
        user_prompt=payload.prompt,
        rag_chunks=rag_chunks,
        preferred_provider=payload.model_provider,
        model_name=payload.model_name,
    )


@router.get("/projects/{project_id}/agents/runs")
async def list_agent_runs(
    project_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[dict[str, object]]:
    enforce_permission(user, PermissionAction.VIEW)
    rows = (
        await session.execute(
            select(AgentRun)
            .where(AgentRun.organization_id == user.organization_id, AgentRun.project_id == project_id)
            .order_by(AgentRun.created_at.desc())
            .limit(50)
        )
    ).scalars().all()
    return [
        {
            "id": str(r.id),
            "agent_key": r.agent_key,
            "status": r.status,
            "approval_request_id": str(r.approval_request_id) if r.approval_request_id else None,
            "error_message": r.error_message,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.post("/projects/{project_id}/documents", status_code=status.HTTP_201_CREATED)
async def ingest_project_document(
    project_id: UUID,
    title: str,
    content: str,
    required_permission: str = "view",
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    """Ingest and deterministically chunk a project document for permission-filtered RAG."""
    enforce_permission(user, PermissionAction.CREATE)
    doc = Document(
        organization_id=user.organization_id,
        project_id=project_id,
        title=title,
        mime_type="text/plain",
        storage_key=f"inline/{project_id}/{title[:40]}",
        status="INDEXED",
        required_permission=required_permission,
        uploaded_by=user.user_id,
    )
    session.add(doc)
    await session.flush()

    chunks = chunk_text(content)
    for idx, chunk_body in enumerate(chunks):
        session.add(
            DocumentChunk(
                organization_id=user.organization_id,
                project_id=project_id,
                document_id=doc.id,
                chunk_index=idx,
                content=chunk_body,
                chunk_metadata={"title": title},
            )
        )
    await session.commit()
    return {"document_id": str(doc.id), "chunks_created": len(chunks), "status": doc.status}


@router.post("/projects/{project_id}/rag/query")
async def query_project_rag(
    project_id: UUID,
    payload: RAGQueryRequest,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    enforce_permission(user, PermissionAction.VIEW)
    allowed_perms = {p.value for p in ROLE_PERMISSIONS.get(user.role_key, set())}
    chunks = await retrieve_authorized_chunks(
        session,
        organization_id=user.organization_id,
        project_id=project_id,
        query_embedding=None,
        allowed_permissions=allowed_perms,
        top_k=payload.top_k,
    )
    return {"query": payload.query, "results": chunks}


@router.post("/projects/{project_id}/traceability/{artifact_id}/impact")
async def impact_analysis(
    project_id: UUID,
    artifact_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    """Run Change Impact Intelligence traversal from an artifact across downstream dependencies."""
    enforce_permission(user, PermissionAction.VIEW)
    return await compute_project_impact_report(
        session,
        organization_id=user.organization_id,
        project_id=project_id,
        root_artifact_id=artifact_id,
    )


@router.get("/projects/{project_id}/ml/evaluations")
async def list_ml_evaluations(
    project_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    """Return real recorded ML evaluations or explicit NOT_TRAINED status."""
    enforce_permission(user, PermissionAction.VIEW)
    rows = (
        await session.execute(
            select(MLEvaluationRun)
            .where(
                MLEvaluationRun.organization_id == user.organization_id,
                MLEvaluationRun.project_id == project_id,
            )
            .order_by(MLEvaluationRun.created_at.desc())
        )
    ).scalars().all()
    if not rows:
        return {
            "status": "NOT_TRAINED",
            "message": "No ML evaluation runs recorded for this project yet.",
            "runs": [],
        }
    return {
        "status": "AVAILABLE",
        "runs": [
            {
                "id": str(r.id),
                "task_name": r.task_name,
                "model_name": r.model_name,
                "status": r.status,
                "sample_count": r.sample_count,
                "metrics": r.metrics_json,
            }
            for r in rows
        ],
    }
