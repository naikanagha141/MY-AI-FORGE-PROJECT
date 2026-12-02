"use client";

import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { ProjectShell } from "@/components/ProjectShell";
import { apiFetch } from "@/lib/api-client";

export default function ProjectSecurityPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const { data } = useQuery({
    queryKey: ["security", projectId],
    queryFn: () =>
      apiFetch<Array<{ id: string; title: string; severity: string; category: string; status: string }>>(
        `/projects/${projectId}/security`,
      ),
  });

  return (
    <ProjectShell projectId={projectId} title="Security Governance">
      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="text-sm font-semibold text-slate-900">Security Findings ({data?.length ?? 0})</h2>
        <div className="mt-3 space-y-2">
          {data?.length ? (
            data.map((f) => (
              <div key={f.id} className="rounded border p-3 text-sm">
                <p className="font-medium">{f.title}</p>
                <p className="text-xs text-slate-500">{f.category} · {f.severity} · {f.status}</p>
              </div>
            ))
          ) : (
            <p className="text-sm text-slate-500">No security findings recorded yet.</p>
          )}
        </div>
      </div>
    </ProjectShell>
  );
}
