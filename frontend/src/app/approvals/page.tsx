"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api-client";
import type { ApprovalProposal } from "@/types/api";

export default function ApprovalsPage() {
  const qc = useQueryClient();
  const [selected, setSelected] = useState<ApprovalProposal | null>(null);
  const [comments, setComments] = useState("");
  const [conflictMsg, setConflictMsg] = useState<string | null>(null);

  const approvalsQuery = useQuery({
    queryKey: ["approvals"],
    queryFn: () => apiFetch<ApprovalProposal[]>("/approvals?status_filter=PENDING"),
  });

  const decideMutation = useMutation({
    mutationFn: ({ id, decision, version }: { id: string; decision: string; version: number }) =>
      apiFetch(`/approvals/${id}/decide`, {
        method: "POST",
        body: JSON.stringify({ decision, expected_version: version, comments }),
      }),
    onSuccess: () => {
      setConflictMsg(null);
      setSelected(null);
      setComments("");
      void qc.invalidateQueries({ queryKey: ["approvals"] });
    },
    onError: (err) => setConflictMsg(err instanceof Error ? err.message : "Failed to apply decision"),
  });

  const active = selected ?? approvalsQuery.data?.[0] ?? null;

  return (
    <AppShell title="Human-in-the-Loop Approval Center">
      {conflictMsg && (
        <div className="mb-4 rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">
          {conflictMsg}
        </div>
      )}
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h2 className="text-sm font-semibold text-slate-800">Pending Proposals ({approvalsQuery.data?.length ?? 0})</h2>
          <div className="mt-3 space-y-2">
            {approvalsQuery.data?.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setSelected(item)}
                className={`w-full rounded-lg border p-3 text-left text-sm transition ${
                  active?.id === item.id ? "border-indigo-500 bg-indigo-50" : "border-slate-200 hover:bg-slate-50"
                }`}
              >
                <p className="font-medium text-slate-900">{item.title}</p>
                <p className="mt-1 text-xs text-slate-500">
                  {item.agent_key ?? "Human"} · {item.model_name ?? "manual"} · v{item.version}
                </p>
              </button>
            ))}
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm lg:col-span-2">
          {active ? (
            <>
              <div className="flex items-start justify-between">
                <div>
                  <h2 className="text-lg font-semibold text-slate-900">{active.title}</h2>
                  <p className="mt-1 text-sm text-slate-600">{active.rationale}</p>
                </div>
                <span className="rounded bg-amber-100 px-2.5 py-1 text-xs font-semibold text-amber-800">
                  {active.status} (v{active.version})
                </span>
              </div>
              <pre className="mt-4 max-h-80 overflow-auto rounded-lg bg-slate-900 p-4 text-xs text-emerald-300">
                {active.diff || "No diff text available."}
              </pre>
              <textarea
                value={comments}
                onChange={(e) => setComments(e.target.value)}
                placeholder="Reviewer comments..."
                rows={2}
                className="mt-4 w-full rounded-lg border px-3 py-2 text-sm"
              />
              <div className="mt-4 flex flex-wrap gap-3">
                <button
                  type="button"
                  onClick={() => decideMutation.mutate({ id: active.id, decision: "APPROVED", version: active.version })}
                  className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700"
                >
                  Approve & Publish
                </button>
                <button
                  type="button"
                  onClick={() => decideMutation.mutate({ id: active.id, decision: "REVISION_REQUESTED", version: active.version })}
                  className="rounded-lg bg-amber-500 px-4 py-2 text-sm font-semibold text-white hover:bg-amber-600"
                >
                  Request Revision
                </button>
                <button
                  type="button"
                  onClick={() => decideMutation.mutate({ id: active.id, decision: "REJECTED", version: active.version })}
                  className="rounded-lg bg-rose-600 px-4 py-2 text-sm font-semibold text-white hover:bg-rose-700"
                >
                  Reject
                </button>
              </div>
            </>
          ) : (
            <p className="text-sm text-slate-500">No pending approval proposals.</p>
          )}
        </div>
      </div>
    </AppShell>
  );
}
