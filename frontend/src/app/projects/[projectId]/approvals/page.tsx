"use client";

import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import Link from "next/link";
import { ProjectShell } from "@/components/ProjectShell";
import { apiFetch } from "@/lib/api-client";
import type { ApprovalProposal } from "@/types/api";

export default function ProjectApprovalsPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const { data } = useQuery({
    queryKey: ["approvals"],
    queryFn: () => apiFetch<ApprovalProposal[]>("/approvals?status_filter=PENDING"),
  });

  const projectApprovals = data?.filter((a) => a.project_id === projectId) ?? [];

  return (
    <ProjectShell projectId={projectId} title="Project Approvals">
      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-slate-900">
            Pending Project Approvals ({projectApprovals.length})
          </h2>
          <Link href="/approvals" className="text-sm font-medium text-indigo-600 hover:underline">
            Open Full Approval Center -&gt;
          </Link>
        </div>
        <div className="mt-3 space-y-2">
          {projectApprovals.map((a) => (
            <div key={a.id} className="rounded border p-3 text-sm">
              <p className="font-medium">{a.title}</p>
              <p className="text-xs text-slate-500">{a.rationale}</p>
            </div>
          ))}
        </div>
      </div>
    </ProjectShell>
  );
}
