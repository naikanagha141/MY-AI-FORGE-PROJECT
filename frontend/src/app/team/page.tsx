"use client";

import { AppShell } from "@/components/AppShell";

export default function TeamPage() {
  return (
    <AppShell title="Team & RBAC Roles">
      <div className="rounded-xl border border-slate-200 bg-white p-6 text-sm text-slate-700">
        AI-FORGE enforces 14 specialized SDLC roles across 8 permission primitives (`view`, `create`, `edit`, `submit_review`, `approve`, `reject`, `execute_sensitive`, `manage_access`). Approved baselines remain protected from direct edits.
      </div>
    </AppShell>
  );
}
