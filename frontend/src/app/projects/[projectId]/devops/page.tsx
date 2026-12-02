"use client";

import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { ProjectShell } from "@/components/ProjectShell";
import { apiFetch } from "@/lib/api-client";

export default function ProjectDevOpsPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const { data } = useQuery({
    queryKey: ["releases", projectId],
    queryFn: () =>
      apiFetch<Array<{ id: string; version_tag: string; status: string; rollback_plan: string }>>(
        `/projects/${projectId}/releases`,
      ),
  });

  return (
    <ProjectShell projectId={projectId} title="DevOps & Releases">
      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="text-sm font-semibold text-slate-900">Releases & Approval Gates</h2>
        <div className="mt-3 space-y-2">
          {data?.length ? (
            data.map((r) => (
              <div key={r.id} className="rounded border p-3 text-sm">
                <p className="font-medium">{r.version_tag} — {r.status}</p>
                <p className="text-xs text-slate-500">Rollback: {r.rollback_plan || "Pending"}</p>
              </div>
            ))
          ) : (
            <p className="text-sm text-slate-500">No releases planned yet.</p>
          )}
        </div>
      </div>
    </ProjectShell>
  );
}
