"use client";

import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { ProjectShell } from "@/components/ProjectShell";
import { apiFetch } from "@/lib/api-client";

export default function ProjectTestingPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const { data } = useQuery({
    queryKey: ["testing", projectId],
    queryFn: () =>
      apiFetch<{
        test_cases: Array<{ id: string; code: string; title: string; test_type: string; last_status: string }>;
        defects: Array<{ id: string; title: string; severity: string; status: string }>;
      }>(`/projects/${projectId}/testing`),
  });

  return (
    <ProjectShell projectId={projectId} title="Testing & QA">
      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <h2 className="text-sm font-semibold text-slate-900">Test Cases ({data?.test_cases.length ?? 0})</h2>
          <div className="mt-3 space-y-2">
            {data?.test_cases.map((t) => (
              <div key={t.id} className="rounded border p-3 text-sm">
                <p className="font-medium">{t.code}: {t.title}</p>
                <p className="text-xs text-slate-500">{t.test_type} · {t.last_status}</p>
              </div>
            ))}
          </div>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <h2 className="text-sm font-semibold text-slate-900">Defects ({data?.defects.length ?? 0})</h2>
          <div className="mt-3 space-y-2">
            {data?.defects.map((d) => (
              <div key={d.id} className="rounded border p-3 text-sm">
                <p className="font-medium">{d.title}</p>
                <p className="text-xs text-slate-500">{d.severity} · {d.status}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </ProjectShell>
  );
}
