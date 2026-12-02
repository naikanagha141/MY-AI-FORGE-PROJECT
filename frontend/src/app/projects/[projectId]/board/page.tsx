"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { useState } from "react";
import { ProjectShell } from "@/components/ProjectShell";
import { apiFetch } from "@/lib/api-client";
import type { TaskItem } from "@/types/api";

const COLUMNS = ["TODO", "IN_PROGRESS", "IN_REVIEW", "DONE"] as const;

export default function ProjectKanbanPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const qc = useQueryClient();
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const tasksQuery = useQuery({
    queryKey: ["tasks", projectId],
    queryFn: () => apiFetch<TaskItem[]>(`/projects/${projectId}/tasks`),
  });

  const moveMutation = useMutation({
    mutationFn: ({ taskId, status, version }: { taskId: string; status: string; version: number }) =>
      apiFetch(`/projects/${projectId}/tasks/${taskId}/status`, {
        method: "PATCH",
        body: JSON.stringify({ status, expected_version: version }),
      }),
    onSuccess: () => {
      setErrorMsg(null);
      void qc.invalidateQueries({ queryKey: ["tasks", projectId] });
    },
    onError: (err) => setErrorMsg(err instanceof Error ? err.message : "Move failed"),
  });

  return (
    <ProjectShell projectId={projectId} title="Kanban Board (OCC Protected)">
      {errorMsg && (
        <div className="mb-4 rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">
          {errorMsg}
        </div>
      )}
      <div className="grid gap-4 md:grid-cols-4">
        {COLUMNS.map((col) => (
          <div key={col} className="rounded-xl border border-slate-200 bg-slate-100 p-3">
            <h3 className="mb-3 text-xs font-bold uppercase text-slate-600">{col.replace("_", " ")}</h3>
            <div className="space-y-2">
              {tasksQuery.data
                ?.filter((t) => t.status === col)
                .map((task) => (
                  <div key={task.id} className="rounded-lg border border-slate-200 bg-white p-3 shadow-sm">
                    <p className="text-xs font-bold text-indigo-600">{task.code} · v{task.version}</p>
                    <p className="mt-1 text-sm font-medium text-slate-900">{task.title}</p>
                    <div className="mt-2 flex flex-wrap gap-1">
                      {COLUMNS.filter((c) => c !== col).map((nextCol) => (
                        <button
                          key={nextCol}
                          type="button"
                          onClick={() =>
                            moveMutation.mutate({ taskId: task.id, status: nextCol, version: task.version })
                          }
                          className="rounded bg-slate-100 px-2 py-0.5 text-[11px] text-slate-700 hover:bg-indigo-100"
                        >
                          -&gt; {nextCol}
                        </button>
                      ))}
                    </div>
                  </div>
                ))}
            </div>
          </div>
        ))}
      </div>
    </ProjectShell>
  );
}
