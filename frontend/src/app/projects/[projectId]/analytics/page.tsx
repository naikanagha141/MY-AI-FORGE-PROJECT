"use client";

import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { ProjectShell } from "@/components/ProjectShell";
import { apiFetch } from "@/lib/api-client";

export default function ProjectAnalyticsMLPage() {
  const { projectId } = useParams<{ projectId: string }>();

  const mlQuery = useQuery({
    queryKey: ["ml-evals", projectId],
    queryFn: () =>
      apiFetch<{ status: string; message?: string; runs: Array<Record<string, unknown>> }>(
        `/projects/${projectId}/ml/evaluations`,
      ),
  });

  const analyticsQuery = useQuery({
    queryKey: ["project-analytics", projectId],
    queryFn: () => apiFetch<Record<string, unknown>>(`/projects/${projectId}/analytics`),
  });

  return (
    <ProjectShell projectId={projectId} title="Project Analytics & ML Intelligence">
      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <h2 className="text-base font-semibold text-slate-900">Traditional ML Models (Effort / Risk / Defect)</h2>
          <p className="mt-2 text-sm text-slate-600">
            Status: <strong>{mlQuery.data?.status ?? "Loading..."}</strong>
          </p>
          {mlQuery.data?.message && <p className="mt-1 text-xs text-slate-500">{mlQuery.data.message}</p>}
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <h2 className="text-base font-semibold text-slate-900">Project Telemetry</h2>
          <pre className="mt-3 rounded bg-slate-50 p-3 text-xs">
            {JSON.stringify(analyticsQuery.data ?? {}, null, 2)}
          </pre>
        </div>
      </div>
    </ProjectShell>
  );
}
