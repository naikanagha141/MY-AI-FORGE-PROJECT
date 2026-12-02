"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api-client";
import type { DashboardSummary, Project } from "@/types/api";

export default function DashboardPage() {
  const summaryQuery = useQuery({
    queryKey: ["dashboard-summary"],
    queryFn: () => apiFetch<DashboardSummary>("/dashboard/summary"),
  });

  const projectsQuery = useQuery({
    queryKey: ["projects"],
    queryFn: () => apiFetch<Project[]>("/projects"),
  });

  const s = summaryQuery.data;

  return (
    <AppShell title="Organization Management Dashboard">
      {summaryQuery.error && (
        <div className="mb-4 rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
          Please <Link href="/login" className="font-semibold underline">sign in</Link> with a running backend API to load live organization metrics.
        </div>
      )}

      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        {[
          { label: "Total Projects", value: s?.total_projects ?? "—" },
          { label: "Active Projects", value: s?.active_projects ?? "—" },
          { label: "Pending Approvals", value: s?.pending_approvals ?? "—" },
          { label: "Open Defects", value: s?.open_defects ?? "—" },
          { label: "Completed", value: s?.completed_projects ?? "—" },
          { label: "Delayed", value: s?.delayed_projects ?? "—" },
          { label: "At-Risk", value: s?.at_risk_projects ?? "—" },
          { label: "AI Agent Runs", value: s?.total_agent_runs ?? "—" },
        ].map((kpi) => (
          <div key={kpi.label} className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
            <p className="text-xs font-medium uppercase text-slate-500">{kpi.label}</p>
            <p className="mt-2 text-2xl font-bold text-slate-900">{kpi.value}</p>
          </div>
        ))}
      </div>

      <div className="mt-6 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-slate-900">Authorized Project Workspaces</h2>
          <Link
            href="/projects/new"
            className="rounded-lg bg-indigo-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-indigo-700"
          >
            + New Project
          </Link>
        </div>
        <div className="mt-4 divide-y divide-slate-100">
          {projectsQuery.data?.length ? (
            projectsQuery.data.map((proj) => (
              <Link
                key={proj.id}
                href={`/projects/${proj.id}/overview`}
                className="flex items-center justify-between py-3 hover:bg-slate-50"
              >
                <div>
                  <p className="font-medium text-slate-900">
                    [{proj.key}] {proj.name}
                  </p>
                  <p className="text-xs text-slate-500">Methodology: {proj.methodology_key}</p>
                </div>
                <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700">
                  {proj.health_status}
                </span>
              </Link>
            ))
          ) : (
            <p className="py-4 text-sm text-slate-500">No projects yet. Create one or seed the Bookstore reference project.</p>
          )}
        </div>
      </div>
    </AppShell>
  );
}
