"use client";

import { useQuery } from "@tanstack/react-query";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api-client";
import type { DashboardSummary } from "@/types/api";

export default function GlobalAnalyticsPage() {
  const { data } = useQuery({
    queryKey: ["dashboard-summary"],
    queryFn: () => apiFetch<DashboardSummary>("/dashboard/summary"),
  });

  return (
    <AppShell title="Organization Engineering Analytics">
      <div className="rounded-xl border border-slate-200 bg-white p-6 text-sm text-slate-700">
        <p className="font-semibold text-slate-900">Live Platform Totals</p>
        <pre className="mt-3 rounded bg-slate-50 p-4 text-xs">
          {JSON.stringify(data ?? { status: "Sign in to view live metrics" }, null, 2)}
        </pre>
      </div>
    </AppShell>
  );
}
