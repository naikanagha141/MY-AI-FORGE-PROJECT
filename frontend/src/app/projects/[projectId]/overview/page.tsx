"use client";

import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { ProjectShell } from "@/components/ProjectShell";
import { apiFetch } from "@/lib/api-client";
import type { WorkflowStage } from "@/types/api";

export default function ProjectOverviewPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const stagesQuery = useQuery({
    queryKey: ["workflow", projectId],
    queryFn: () => apiFetch<WorkflowStage[]>(`/projects/${projectId}/workflow`),
  });

  return (
    <ProjectShell projectId={projectId} title="Project Workspace — Overview & Readiness">
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-base font-semibold text-slate-900">Adaptive SDLC Phase Readiness</h2>
        <div className="mt-4 grid gap-3 md:grid-cols-3">
          {stagesQuery.data?.map((stage) => (
            <div key={stage.id} className="rounded-lg border border-slate-200 p-4">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-slate-500">Stage {stage.sequence_order}</span>
                <span
                  className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                    stage.status === "ACTIVE" || stage.status === "READY"
                      ? "bg-emerald-50 text-emerald-700"
                      : "bg-slate-100 text-slate-600"
                  }`}
                >
                  {stage.status}
                </span>
              </div>
              <p className="mt-2 font-medium text-slate-900">{stage.name}</p>
              <p className="mt-1 text-xs text-slate-500">
                Agents: {stage.assigned_agents.join(", ") || "None"}
              </p>
            </div>
          ))}
        </div>
      </div>
    </ProjectShell>
  );
}
