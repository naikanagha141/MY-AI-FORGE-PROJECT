"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { useState } from "react";
import { ProjectShell } from "@/components/ProjectShell";
import { apiFetch } from "@/lib/api-client";
import type { ImpactReport } from "@/types/api";

export default function ProjectImpactPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const [selectedArtifactId, setSelectedArtifactId] = useState("");

  const artifactsQuery = useQuery({
    queryKey: ["artifacts", projectId],
    queryFn: () =>
      apiFetch<Array<{ id: string; title: string; artifact_type: string; sdlc_phase: string; status: string }>>(
        `/projects/${projectId}/artifacts`,
      ),
  });

  const impactMutation = useMutation({
    mutationFn: (artifactId: string) =>
      apiFetch<ImpactReport>(`/projects/${projectId}/traceability/${artifactId}/impact`, {
        method: "POST",
      }),
  });

  return (
    <ProjectShell projectId={projectId} title="Change Impact Intelligence & Traceability">
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-base font-semibold text-slate-900">Analyze Downstream Change Impact</h2>
        <div className="mt-3 flex flex-wrap gap-3">
          <select
            value={selectedArtifactId}
            onChange={(e) => setSelectedArtifactId(e.target.value)}
            className="min-w-72 rounded-lg border px-3 py-2 text-sm"
          >
            <option value="">Select source artifact...</option>
            {artifactsQuery.data?.map((a) => (
              <option key={a.id} value={a.id}>
                [{a.artifact_type}] {a.title}
              </option>
            ))}
          </select>
          <button
            type="button"
            disabled={!selectedArtifactId || impactMutation.isPending}
            onClick={() => impactMutation.mutate(selectedArtifactId)}
            className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
          >
            Run Impact Analysis
          </button>
        </div>

        {impactMutation.data && (
          <div className="mt-5 space-y-3">
            <p className="text-sm font-medium text-slate-800">
              Impacted Artifacts: {impactMutation.data.impacted_count} · Affected Phases:{" "}
              {impactMutation.data.affected_phases.join(", ") || "None"}
            </p>
            {impactMutation.data.impacted_artifacts.map((item) => (
              <div key={item.artifact_id} className="rounded-lg border border-slate-200 p-3 text-sm">
                <p className="font-semibold text-slate-900">
                  [{item.artifact_type}] {item.title}
                </p>
                <p className="text-xs text-slate-500">
                  Phase: {item.sdlc_phase} · Hop: {item.hop_distance} · Confidence: {item.confidence}%
                </p>
              </div>
            ))}
          </div>
        )}
      </div>
    </ProjectShell>
  );
}
