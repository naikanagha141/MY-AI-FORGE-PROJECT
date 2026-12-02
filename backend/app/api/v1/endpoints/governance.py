"""Shared Artifacts, Versioning, Diff, Human Approvals (OCC + FOR UPDATE), and Workflow Handoffs."""

from __future__ import annotations

import difflib
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.concurrency import assert_expected_version
from app.core.database import get_db_session
from app.core.deps import CurrentUserContext, enforce_permission, get_current_user
from app.core.outbox import enqueue_outbox_event
from app.core.security import PermissionAction
from app.models.foundation import AuditLog
from app.models.governance import (
    ActivityLog,
    ApprovalDecision,
    ApprovalRequest,
    Artifact,
    ArtifactVersion,
    WorkflowStage,
)
from app.schemas.domain import (
    ApprovalDecisionRequest,
    ArtifactCreateRequest,
    ArtifactRevisionRequest,
)
from app.workflows.engine import evaluate_and_handoff_project_stages

router = APIRouter(tags=["governance"])


def compute_unified_diff(original: str, proposed: str, *, title: str = "artifact") -> str:
    """Compute a unified diff between original and proposed artifact content."""
    return "\n".join(
        difflib.unified_diff(
            original.splitlines(),
            proposed.splitlines(),
            fromfile=f"{title} (approved)",
            tofile=f"{title} (proposed)",
            lineterm="",
        )
    )


@router.get("/projects/{project_id}/artifacts")
async def list_project_artifacts(
    project_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[dict[str, object]]:
    enforce_permission(user, PermissionAction.VIEW)
    rows = (
        await session.execute(
            select(Artifact).where(
                Artifact.organization_id == user.organization_id,
                Artifact.project_id == project_id,
                Artifact.deleted_at.is_(None),
            )
        )
    ).scalars().all()
    return [
        {
            "id": str(a.id),
            "artifact_type": a.artifact_type,
            "sdlc_phase": a.sdlc_phase,
            "title": a.title,
            "status": a.status,
            "current_version_num": a.current_version_num,
            "content_summary": a.content_summary,
            "version": a.version,
        }
        for a in rows
    ]


@router.post("/projects/{project_id}/artifacts", status_code=status.HTTP_201_CREATED)
async def create_artifact(
    project_id: UUID,
    payload: ArtifactCreateRequest,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    enforce_permission(user, PermissionAction.CREATE)
    art = Artifact(
        organization_id=user.organization_id,
        project_id=project_id,
        artifact_type=payload.artifact_type,
        sdlc_phase=payload.sdlc_phase,
        title=payload.title,
        status="DRAFT",
        owner_user_id=user.user_id,
        content_summary=payload.content_text[:500],
        content_payload=payload.content_payload,
    )
    session.add(art)
    await session.flush()

    session.add(
        ArtifactVersion(
            organization_id=user.organization_id,
            artifact_id=art.id,
            version_num=1,
            status="DRAFT",
            content_text=payload.content_text,
            content_payload=payload.content_payload,
            created_by_user_id=user.user_id,
        )
    )
    await session.commit()
    return {"id": str(art.id), "status": art.status, "version": art.version}


@router.post("/projects/{project_id}/artifacts/{artifact_id}/propose-revision", status_code=status.HTTP_201_CREATED)
async def propose_artifact_revision(
    project_id: UUID,
    artifact_id: UUID,
    payload: ArtifactRevisionRequest,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    """Create a human-reviewed ApprovalRequest instead of mutating an approved baseline."""
    enforce_permission(user, PermissionAction.SUBMIT_REVIEW)
    art = (
        await session.execute(
            select(Artifact)
            .where(
                Artifact.id == artifact_id,
                Artifact.project_id == project_id,
                Artifact.organization_id == user.organization_id,
            )
            .with_for_update()
        )
    ).scalar_one_or_none()
    if art is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artifact not found.")

    assert_expected_version(
        resource_type="Artifact",
        resource_id=str(art.id),
        expected_version=payload.expected_version,
        actual_version=art.version,
    )

    latest_ver = (
        await session.execute(
            select(ArtifactVersion)
            .where(ArtifactVersion.artifact_id == art.id)
            .order_by(ArtifactVersion.version_num.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    orig_text = latest_ver.content_text if latest_ver else (art.content_summary or "")

    approval = ApprovalRequest(
        organization_id=user.organization_id,
        project_id=project_id,
        artifact_id=art.id,
        title=payload.title,
        original_content=orig_text,
        proposed_content=payload.proposed_content,
        rationale=payload.rationale,
        requested_by_user_id=user.user_id,
    )
    session.add(approval)
    await session.commit()
    await session.refresh(approval)
    return {
        "approval_request_id": str(approval.id),
        "status": approval.status,
        "diff": compute_unified_diff(orig_text, payload.proposed_content, title=art.title),
    }


@router.get("/approvals")
async def list_approvals(
    status_filter: str = "PENDING",
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[dict[str, object]]:
    enforce_permission(user, PermissionAction.VIEW)
    rows = (
        await session.execute(
            select(ApprovalRequest)
            .where(
                ApprovalRequest.organization_id == user.organization_id,
                ApprovalRequest.status == status_filter,
            )
            .order_by(ApprovalRequest.created_at.desc())
        )
    ).scalars().all()
    return [
        {
            "id": str(a.id),
            "project_id": str(a.project_id),
            "artifact_id": str(a.artifact_id),
            "title": a.title,
            "proposal_type": a.proposal_type,
            "status": a.status,
            "agent_key": a.agent_key,
            "model_name": a.model_name,
            "rationale": a.rationale,
            "diff": compute_unified_diff(a.original_content, a.proposed_content, title=a.title),
            "affected_artifact_ids": a.affected_artifact_ids,
            "version": a.version,
        }
        for a in rows
    ]


@router.post("/approvals/{approval_id}/decide")
async def decide_approval(
    approval_id: UUID,
    payload: ApprovalDecisionRequest,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    """Atomically approve/reject a proposal using FOR UPDATE + OCC + Outbox + Phase Handoff."""
    if payload.decision not in {"APPROVED", "EDITED_AND_APPROVED", "REJECTED", "REVISION_REQUESTED"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported decision.")

    required_action = (
        PermissionAction.APPROVE
        if payload.decision in {"APPROVED", "EDITED_AND_APPROVED"}
        else PermissionAction.REJECT
    )
    enforce_permission(user, required_action)

    req = (
        await session.execute(
            select(ApprovalRequest)
            .where(
                ApprovalRequest.id == approval_id,
                ApprovalRequest.organization_id == user.organization_id,
            )
            .with_for_update()
        )
    ).scalar_one_or_none()
    if req is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval request not found.")
    if req.status != "PENDING":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Proposal already {req.status}.")

    assert_expected_version(
        resource_type="ApprovalRequest",
        resource_id=str(req.id),
        expected_version=payload.expected_version,
        actual_version=req.version,
    )

    req.status = payload.decision
    req.version += 1
    session.add(
        ApprovalDecision(
            organization_id=user.organization_id,
            approval_request_id=req.id,
            reviewer_user_id=user.user_id,
            decision=payload.decision,
            comments=payload.comments,
        )
    )

    handoff_results = []
    if payload.decision in {"APPROVED", "EDITED_AND_APPROVED"}:
        art = (
            await session.execute(
                select(Artifact).where(Artifact.id == req.artifact_id).with_for_update()
            )
        ).scalar_one()
        final_content = (
            payload.edited_content
            if payload.decision == "EDITED_AND_APPROVED" and payload.edited_content
            else req.proposed_content
        )
        new_ver_num = art.current_version_num + 1
        art.current_version_num = new_ver_num
        art.status = "APPROVED"
        art.content_summary = final_content[:500]
        art.version += 1
        session.add(
            ArtifactVersion(
                organization_id=user.organization_id,
                artifact_id=art.id,
                version_num=new_ver_num,
                status="APPROVED",
                content_text=final_content,
                created_by_user_id=user.user_id,
                created_by_agent=req.agent_key,
            )
        )
        handoff_results = await evaluate_and_handoff_project_stages(
            session,
            organization_id=user.organization_id,
            project_id=req.project_id,
        )

    session.add(
        AuditLog(
            organization_id=user.organization_id,
            project_id=req.project_id,
            actor_user_id=user.user_id,
            action=f"APPROVAL_{payload.decision}",
            resource_type="ApprovalRequest",
            resource_id=str(req.id),
            details={"comments": payload.comments},
        )
    )
    await enqueue_outbox_event(
        session,
        organization_id=user.organization_id,
        project_id=req.project_id,
        event_type="approval.decided",
        payload={"approval_id": str(req.id), "decision": payload.decision},
    )
    await session.commit()

    return {
        "approval_id": str(req.id),
        "status": req.status,
        "unlocked_stages": [
            r.stage_key for r in handoff_results if r.new_status == "READY" and r.previous_status == "LOCKED"
        ],
    }


@router.get("/projects/{project_id}/workflow")
async def get_project_workflow(
    project_id: UUID,
    user: CurrentUserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[dict[str, object]]:
    enforce_permission(user, PermissionAction.VIEW)
    stages = (
        await session.execute(
            select(WorkflowStage)
            .where(
                WorkflowStage.organization_id == user.organization_id,
                WorkflowStage.project_id == project_id,
            )
            .order_by(WorkflowStage.sequence_order.asc())
        )
    ).scalars().all()
    return [
        {
            "id": str(s.id),
            "stage_key": s.stage_key,
            "name": s.name,
            "sequence_order": s.sequence_order,
            "status": s.status,
            "approval_gate_required": s.approval_gate_required,
            "assigned_roles": s.assigned_roles,
            "assigned_agents": s.assigned_agents,
            "entry_criteria": s.entry_criteria,
        }
        for s in stages
    ]
