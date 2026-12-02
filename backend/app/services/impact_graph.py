"""Pure BFS Change Impact Intelligence traceability graph engine."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TraceNode:
    artifact_id: str
    title: str
    artifact_type: str
    sdlc_phase: str
    status: str


@dataclass(frozen=True, slots=True)
class ImpactedArtifact:
    artifact_id: str
    title: str
    artifact_type: str
    sdlc_phase: str
    hop_distance: int
    confidence: int
    evidence_path: list[str]


def analyze_change_impact(
    *,
    root_artifact_id: str,
    nodes_by_id: dict[str, TraceNode],
    edges: list[tuple[str, str, str, int]],
) -> list[ImpactedArtifact]:
    """Traverse downstream artifact_relationships via BFS to produce an ordered Impact Report."""
    adjacency: dict[str, list[tuple[str, str, int]]] = {}
    for src, dst, rel_type, conf in edges:
        adjacency.setdefault(src, []).append((dst, rel_type, conf))

    visited: set[str] = {root_artifact_id}
    queue: deque[tuple[str, int, int, list[str]]] = deque([(root_artifact_id, 0, 100, [root_artifact_id])])
    impacted: list[ImpactedArtifact] = []

    while queue:
        current_id, depth, current_conf, path = queue.popleft()
        for neighbor_id, rel_type, edge_conf in adjacency.get(current_id, []):
            if neighbor_id in visited:
                continue
            visited.add(neighbor_id)
            next_depth = depth + 1
            propagated_conf = max(10, round((current_conf * edge_conf) / 100))
            next_path = [*path, f"--({rel_type})-->", neighbor_id]
            node = nodes_by_id.get(neighbor_id)
            if node is not None:
                impacted.append(
                    ImpactedArtifact(
                        artifact_id=node.artifact_id,
                        title=node.title,
                        artifact_type=node.artifact_type,
                        sdlc_phase=node.sdlc_phase,
                        hop_distance=next_depth,
                        confidence=propagated_conf,
                        evidence_path=next_path,
                    )
                )
            queue.append((neighbor_id, next_depth, propagated_conf, next_path))

    return impacted
