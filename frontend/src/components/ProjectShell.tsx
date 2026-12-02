"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ReactNode } from "react";
import { AppShell } from "./AppShell";

const PROJECT_SECTIONS = [
  { slug: "overview", label: "Overview & Readiness" },
  { slug: "requirements", label: "Requirements" },
  { slug: "board", label: "Backlog & Kanban" },
  { slug: "approvals", label: "Project Approvals" },
  { slug: "impact", label: "Change Impact Graph" },
  { slug: "documents", label: "Shared Docs & RAG" },
  { slug: "testing", label: "Testing & QA" },
  { slug: "security", label: "Security" },
  { slug: "devops", label: "DevOps & Releases" },
  { slug: "analytics", label: "Analytics & ML" },
];

export function ProjectShell({
  projectId,
  title,
  children,
}: {
  projectId: string;
  title: string;
  children: ReactNode;
}) {
  const pathname = usePathname();

  return (
    <AppShell title={title}>
      <div className="mb-5 flex flex-wrap gap-2 border-b border-slate-200 pb-3">
        {PROJECT_SECTIONS.map((sec) => {
          const href = `/projects/${projectId}/${sec.slug}`;
          const active = pathname === href;
          return (
            <Link
              key={sec.slug}
              href={href}
              className={`rounded-md px-3 py-1.5 text-sm font-medium transition ${
                active
                  ? "bg-indigo-600 text-white"
                  : "bg-white text-slate-700 ring-1 ring-slate-200 hover:bg-slate-100"
              }`}
            >
              {sec.label}
            </Link>
          );
        })}
      </div>
      {children}
    </AppShell>
  );
}
