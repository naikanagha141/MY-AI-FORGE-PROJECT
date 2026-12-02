"use client";

import { AppShell } from "@/components/AppShell";

export default function MyTasksPage() {
  return (
    <AppShell title="My Tasks">
      <div className="rounded-xl border border-slate-200 bg-white p-6 text-sm text-slate-600">
        Select a project workspace under <strong>Projects</strong> to view and move assigned Kanban tasks with optimistic concurrency protection.
      </div>
    </AppShell>
  );
}
