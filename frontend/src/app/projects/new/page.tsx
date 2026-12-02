"use client";

import { useMutation } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api-client";
import type { Project } from "@/types/api";

const METHODOLOGIES = [
  { key: "agile_scrum", label: "Agile / Scrum" },
  { key: "waterfall", label: "Waterfall" },
  { key: "iterative", label: "Iterative" },
  { key: "incremental", label: "Incremental" },
  { key: "v_model", label: "V-Model" },
  { key: "spiral", label: "Spiral" },
  { key: "hybrid", label: "Hybrid" },
];

export default function NewProjectPage() {
  const router = useRouter();
  const [key, setKey] = useState("");
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [methodologyKey, setMethodologyKey] = useState("agile_scrum");

  const createMutation = useMutation({
    mutationFn: () =>
      apiFetch<Project>("/projects", {
        method: "POST",
        body: JSON.stringify({ key, name, description, methodology_key: methodologyKey }),
      }),
    onSuccess: (created) => router.push(`/projects/${created.id}/overview`),
  });

  return (
    <AppShell title="Create SDLC Project">
      <div className="max-w-xl rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700">Project Key (e.g. BMS)</label>
            <input value={key} onChange={(e) => setKey(e.target.value)} className="mt-1 w-full rounded-lg border px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700">Project Name</label>
            <input value={name} onChange={(e) => setName(e.target.value)} className="mt-1 w-full rounded-lg border px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700">SDLC Methodology</label>
            <select
              value={methodologyKey}
              onChange={(e) => setMethodologyKey(e.target.value)}
              className="mt-1 w-full rounded-lg border px-3 py-2 text-sm"
            >
              {METHODOLOGIES.map((m) => (
                <option key={m.key} value={m.key}>
                  {m.label}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700">Objectives & Scope</label>
            <textarea value={description} onChange={(e) => setDescription(e.target.value)} rows={3} className="mt-1 w-full rounded-lg border px-3 py-2 text-sm" />
          </div>
          {createMutation.error && (
            <p className="text-sm text-rose-600">{createMutation.error.message}</p>
          )}
          <button
            type="button"
            onClick={() => createMutation.mutate()}
            disabled={createMutation.isPending || !key || !name}
            className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
          >
            {createMutation.isPending ? "Creating Workspace..." : "Create Project Workspace"}
          </button>
        </div>
      </div>
    </AppShell>
  );
}
