"""Change Impact Intelligence and Requirement-to-Release Traceability Graph Engine."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.governance import Artifact, ArtifactRelationship
from app.services.impact_graph import ImpactedArtifact, TraceNode, analyze_change_impact


async def compute_project_impact_report(
    session: AsyncSession,
    *,
    organization_id: UUID,
    project_id: UUID,
    root_artifact_id: UUID,
) -> dict[str, object]:
    """Load project traceability graph from PostgreSQL and compute downstream change impact."""
    artifacts = (
        await session.execute(
            select(Artifact).where(
                Artifact.organization_id == organization_id,
                Artifact.project_id == project_id,
                Artifact.deleted_at.is_(None),
            )
        )
    ).scalars().all()
    rels = (
        await session.execute(
            select(ArtifactRelationship).where(
                ArtifactRelationship.organization_id == organization_id,
                ArtifactRelationship.project_id == project_id,
            )
        )
    ).scalars().all()

    nodes_by_id = {
        str(a.id): TraceNode(
            artifact_id=str(a.id),
            title=a.title,
            artifact_type=a.artifact_type,
            sdlc_phase=a.sdlc_phase,
            status=a.status,
        )
        for a in artifacts
    }
    edges = [
        (str(r.source_artifact_id), str(r.target_artifact_id), r.relationship_type, r.confidence)
        for r in rels
    ]
    impacted = analyze_change_impact(
        root_artifact_id=str(root_artifact_id),
        nodes_by_id=nodes_by_id,
        edges=edges,
    )
    affected_phases = sorted({item.sdlc_phase for item in impacted})
    return {
        "root_artifact_id": str(root_artifact_id),
        "affected_phases": affected_phases,
        "impacted_count": len(impacted),
        "impacted_artifacts": [
            {
                "artifact_id": i.artifact_id,
                "title": i.title,
                "artifact_type": i.artifact_type,
                "sdlc_phase": i.sdlc_phase,
                "hop_distance": i.hop_distance,
                "confidence": i.confidence,
                "evidence_path": i.evidence_path,
            }
            for i in impacted
        ],
    }
