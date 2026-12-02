"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { useState } from "react";
import { ProjectShell } from "@/components/ProjectShell";
import { apiFetch } from "@/lib/api-client";

export default function ProjectRequirementsPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const qc = useQueryClient();
  const [code, setCode] = useState("");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");

  const reqsQuery = useQuery({
    queryKey: ["requirements", projectId],
    queryFn: () =>
      apiFetch<Array<{ id: string; code: string; title: string; description: string; status: string }>>(
        `/projects/${projectId}/requirements`,
      ),
  });

  const createMutation = useMutation({
    mutationFn: () =>
      apiFetch(`/projects/${projectId}/requirements`, {
        method: "POST",
        body: JSON.stringify({ code, title, description }),
      }),
    onSuccess: () => {
      setCode("");
      setTitle("");
      setDescription("");
      void qc.invalidateQueries({ queryKey: ["requirements", projectId] });
    },
  });

  return (
    <ProjectShell projectId={projectId} title="Requirements">
      <div className="mb-6 rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="text-sm font-semibold text-slate-900">Add Requirement</h2>
        <div className="mt-3 grid gap-3 md:grid-cols-3">
          <input value={code} onChange={(e) => setCode(e.target.value)} placeholder="Code (REQ-01)" className="rounded-lg border px-3 py-2 text-sm" />
          <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Title" className="rounded-lg border px-3 py-2 text-sm md:col-span-2" />
          <textarea value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Detailed requirement..." rows={2} className="rounded-lg border px-3 py-2 text-sm md:col-span-3" />
        </div>
        <button
          type="button"
          onClick={() => createMutation.mutate()}
          disabled={!code || !title || !description}
          className="mt-3 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
        >
          Save Requirement
        </button>
      </div>

      <div className="divide-y divide-slate-200 rounded-xl border border-slate-200 bg-white">
        {reqsQuery.data?.map((r) => (
          <div key={r.id} className="p-4">
            <div className="flex items-center justify-between">
              <span className="font-semibold text-slate-900">{r.code}: {r.title}</span>
              <span className="rounded bg-slate-100 px-2 py-0.5 text-xs">{r.status}</span>
            </div>
            <p className="mt-1 text-sm text-slate-600">{r.description}</p>
          </div>
        ))}
      </div>
    </ProjectShell>
  );
}
