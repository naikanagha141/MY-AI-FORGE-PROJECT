"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api-client";
import type { Project } from "@/types/api";

export default function ProjectsPage() {
  const qc = useQueryClient();
  const { data: projects, isLoading } = useQuery({
    queryKey: ["projects"],
    queryFn: () => apiFetch<Project[]>("/projects"),
  });

  const seedMutation = useMutation({
    mutationFn: () => apiFetch("/projects/seed-bookstore", { method: "POST" }),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ["projects"] }),
  });

  return (
    <AppShell title="Projects">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <p className="text-sm text-slate-600">Select a workspace or create a methodology-adaptive project.</p>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => seedMutation.mutate()}
            disabled={seedMutation.isPending}
            className="rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-2 text-sm font-medium text-indigo-700 hover:bg-indigo-100"
          >
            {seedMutation.isPending ? "Seeding..." : "Seed Bookstore Reference Project"}
          </button>
          <Link
            href="/projects/new"
            className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700"
          >
            Create Project
          </Link>
        </div>
      </div>

      {isLoading ? (
        <p className="text-sm text-slate-500">Loading projects...</p>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {projects?.map((p) => (
            <Link
              key={p.id}
              href={`/projects/${p.id}/overview`}
              className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-indigo-300"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold uppercase text-indigo-600">{p.key}</span>
                <span className="rounded bg-slate-100 px-2 py-0.5 text-xs text-slate-700">{p.methodology_key}</span>
              </div>
              <h3 className="mt-2 font-semibold text-slate-900">{p.name}</h3>
              <p className="mt-1 line-clamp-2 text-sm text-slate-500">{p.description || "No description."}</p>
            </Link>
          ))}
        </div>
      )}
    </AppShell>
  );
}
