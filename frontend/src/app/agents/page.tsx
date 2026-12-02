"use client";

import { useQuery } from "@tanstack/react-query";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api-client";
import type { SpecialistAgent } from "@/types/api";

export default function AgentsCenterPage() {
  const agentsQuery = useQuery({
    queryKey: ["agents"],
    queryFn: () => apiFetch<SpecialistAgent[]>("/agents"),
  });

  const modelsQuery = useQuery({
    queryKey: ["model-availability"],
    queryFn: () => apiFetch<Record<string, boolean>>("/models/availability"),
  });

  return (
    <AppShell title="AI Agent Center & Model Router">
      <div className="mb-6 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-sm font-semibold text-slate-900">Model Router Provider Availability</h2>
        <div className="mt-3 flex flex-wrap gap-3">
          {modelsQuery.data ? (
            Object.entries(modelsQuery.data).map(([provider, ok]) => (
              <span
                key={provider}
                className={`rounded-full px-3 py-1 text-xs font-medium ${
                  ok ? "bg-emerald-50 text-emerald-700" : "bg-slate-100 text-slate-600"
                }`}
              >
                {provider}: {ok ? "Available" : "Unavailable"}
              </span>
            ))
          ) : (
            <span className="text-xs text-slate-500">Checking providers...</span>
          )}
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        {agentsQuery.data?.map((agent) => (
          <div key={agent.key} className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
            <span className="rounded bg-indigo-50 px-2 py-0.5 text-xs font-medium text-indigo-700">
              Phase: {agent.sdlc_phase}
            </span>
            <h3 className="mt-2 font-semibold text-slate-900">{agent.name}</h3>
            <p className="mt-1 text-xs text-slate-500">Output: {agent.target_artifact_type}</p>
            <p className="mt-2 text-xs font-medium text-emerald-700">
              {agent.requires_human_approval ? "Human approval required" : "Advisory"}
            </p>
          </div>
        ))}
      </div>
    </AppShell>
  );
}
