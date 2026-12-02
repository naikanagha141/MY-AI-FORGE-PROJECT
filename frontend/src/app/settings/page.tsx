"use client";

import { useQuery } from "@tanstack/react-query";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api-client";

export default function SettingsPage() {
  const { data } = useQuery({
    queryKey: ["system-info"],
    queryFn: () => apiFetch<Record<string, unknown>>("/system/info"),
  });

  return (
    <AppShell title="Platform Settings & System Diagnostics">
      <div className="rounded-xl border border-slate-200 bg-white p-6">
        <h2 className="text-sm font-semibold text-slate-900">Backend Runtime Architecture</h2>
        <pre className="mt-3 rounded bg-slate-50 p-4 text-xs text-slate-700">
          {JSON.stringify(data ?? { status: "Backend offline" }, null, 2)}
        </pre>
      </div>
    </AppShell>
  );
}
