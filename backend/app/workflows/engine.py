"""Adaptive SDLC phase readiness and automatic approval-controlled handoff evaluator."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.outbox import enqueue_outbox_event
from app.models.governance import ActivityLog, Artifact, WorkflowStage
from app.workflows.readiness import StageEvaluationResult, evaluate_stage_readiness


async def evaluate_and_handoff_project_stages(
    session: AsyncSession,
    *,
    organization_id: UUID,
    project_id: UUID,
) -> list[StageEvaluationResult]:
    """Lock project workflow stages (FOR UPDATE), evaluate prerequisites, and unlock ready stages."""
    stages = (
        await session.execute(
            select(WorkflowStage)
            .where(WorkflowStage.project_id == project_id)
            .order_by(WorkflowStage.sequence_order.asc())
            .with_for_update()
        )
    ).scalars().all()

    approved_types = set(
        (
            await session.execute(
                select(Artifact.artifact_type).where(
                    Artifact.project_id == project_id,
                    Artifact.status == "APPROVED",
                    Artifact.deleted_at.is_(None),
                )
            )
        )
        .scalars()
        .all()
    )
    completed_stages = {s.stage_key for s in stages if s.status in {"COMPLETED", "APPROVED"}}

    results: list[StageEvaluationResult] = []
    for stage in stages:
        res = evaluate_stage_readiness(
            stage_key=stage.stage_key,
            current_status=stage.status,
            entry_criteria=stage.entry_criteria,
            completed_stages=completed_stages,
            approved_artifact_types=approved_types,
        )
        results.append(res)
        if res.new_status != stage.status:
            stage.status = res.new_status
            stage.version += 1
            session.add(
                ActivityLog(
                    organization_id=organization_id,
                    project_id=project_id,
                    action="WORKFLOW_PHASE_READY",
                    summary=f"Stage '{stage.name}' satisfied prerequisites and transitioned to {stage.status}.",
                )
            )
            await enqueue_outbox_event(
                session,
                organization_id=organization_id,
                project_id=project_id,
                event_type="workflow.phase_ready",
                payload={
                    "stage_id": str(stage.id),
                    "stage_key": stage.stage_key,
                    "assigned_agents": stage.assigned_agents,
                },
            )
    return results
