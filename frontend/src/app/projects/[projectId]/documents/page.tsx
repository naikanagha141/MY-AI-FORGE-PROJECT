"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { useState } from "react";
import { ProjectShell } from "@/components/ProjectShell";
import { apiFetch } from "@/lib/api-client";

export default function ProjectDocumentsPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const qc = useQueryClient();
  const [queryText, setQueryText] = useState("");
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");

  const artifactsQuery = useQuery({
    queryKey: ["artifacts", projectId],
    queryFn: () =>
      apiFetch<Array<{ id: string; title: string; artifact_type: string; status: string; current_version_num: number }>>(
        `/projects/${projectId}/artifacts`,
      ),
  });

  const ingestMutation = useMutation({
    mutationFn: () =>
      apiFetch(`/projects/${projectId}/documents?title=${encodeURIComponent(title)}&content=${encodeURIComponent(content)}`, {
        method: "POST",
      }),
    onSuccess: () => {
      setTitle("");
      setContent("");
      void qc.invalidateQueries({ queryKey: ["artifacts", projectId] });
    },
  });

  const ragMutation = useMutation({
    mutationFn: () =>
      apiFetch<{ results: Array<{ source: string; content: string }> }>(`/projects/${projectId}/rag/query`, {
        method: "POST",
        body: JSON.stringify({ query: queryText, top_k: 5 }),
      }),
  });

  return (
    <ProjectShell projectId={projectId} title="Shared Artifact Library & Project RAG">
      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <h2 className="text-sm font-semibold text-slate-900">Ingest Document into Project Memory</h2>
          <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Document title" className="mt-3 w-full rounded-lg border px-3 py-2 text-sm" />
          <textarea value={content} onChange={(e) => setContent(e.target.value)} placeholder="Document text..." rows={3} className="mt-2 w-full rounded-lg border px-3 py-2 text-sm" />
          <button
            type="button"
            onClick={() => ingestMutation.mutate()}
            disabled={!title || !content}
            className="mt-3 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
          >
            Index Chunks
          </button>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <h2 className="text-sm font-semibold text-slate-900">Permission-Filtered RAG Search</h2>
          <div className="mt-3 flex gap-2">
            <input value={queryText} onChange={(e) => setQueryText(e.target.value)} placeholder="Query project memory..." className="flex-1 rounded-lg border px-3 py-2 text-sm" />
            <button
              type="button"
              onClick={() => ragMutation.mutate()}
              disabled={!queryText}
              className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white"
            >
              Search
            </button>
          </div>
          <div className="mt-3 space-y-2">
            {ragMutation.data?.results.map((r, i) => (
              <div key={i} className="rounded border bg-slate-50 p-2 text-xs">
                <p className="font-semibold text-indigo-700">{r.source}</p>
                <p className="mt-1 text-slate-700">{r.content}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="mt-6 rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="text-sm font-semibold text-slate-900">Shared Project Artifacts</h2>
        <div className="mt-3 divide-y divide-slate-100">
          {artifactsQuery.data?.map((a) => (
            <div key={a.id} className="flex items-center justify-between py-2.5 text-sm">
              <span>[{a.artifact_type}] {a.title}</span>
              <span className="rounded bg-slate-100 px-2 py-0.5 text-xs">{a.status} · v{a.current_version_num}</span>
            </div>
          ))}
        </div>
      </div>
    </ProjectShell>
  );
}
