"""Pure deterministic stage readiness evaluator."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StageEvaluationResult:
    stage_key: str
    previous_status: str
    new_status: str
    is_ready: bool
    missing_upstream_stages: list[str]
    missing_artifact_types: list[str]


def evaluate_stage_readiness(
    *,
    stage_key: str,
    current_status: str,
    entry_criteria: dict[str, object],
    completed_stages: set[str],
    approved_artifact_types: set[str],
) -> StageEvaluationResult:
    """Pure deterministic readiness check for a workflow stage."""
    req_stages = [str(s) for s in entry_criteria.get("required_upstream_stages", [])]  # type: ignore[union-attr]
    req_artifacts = [str(a) for a in entry_criteria.get("required_approved_artifact_types", [])]  # type: ignore[union-attr]

    missing_stages = [s for s in req_stages if s not in completed_stages]
    missing_artifacts = [a for a in req_artifacts if a not in approved_artifact_types]
    is_ready = not missing_stages and not missing_artifacts

    new_status = current_status
    if current_status == "LOCKED" and is_ready:
        new_status = "READY"
    return StageEvaluationResult(
        stage_key=stage_key,
        previous_status=current_status,
        new_status=new_status,
        is_ready=is_ready,
        missing_upstream_stages=missing_stages,
        missing_artifact_types=missing_artifacts,
    )
