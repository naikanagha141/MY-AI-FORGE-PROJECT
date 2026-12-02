"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Activity,
  Bell,
  Bot,
  CheckSquare,
  FolderKanban,
  LayoutDashboard,
  LogOut,
  Settings,
  ShieldCheck,
  Users,
} from "lucide-react";
import { ReactNode, useEffect } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { clearStoredSession, subscribeToOrgEvents } from "@/lib/api-client";

const GLOBAL_NAV = [
  { href: "/dashboard", label: "Org Dashboard", icon: LayoutDashboard },
  { href: "/projects", label: "Projects", icon: FolderKanban },
  { href: "/my-tasks", label: "My Tasks", icon: CheckSquare },
  { href: "/approvals", label: "Approval Center", icon: ShieldCheck },
  { href: "/agents", label: "AI Agent Center", icon: Bot },
  { href: "/team", label: "Team & Resources", icon: Users },
  { href: "/analytics", label: "Analytics", icon: Activity },
  { href: "/notifications", label: "Notifications", icon: Bell },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function AppShell({ title, children }: { title: string; children: ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const queryClient = useQueryClient();

  useEffect(() => {
    return subscribeToOrgEvents(() => {
      void queryClient.invalidateQueries();
    });
  }, [queryClient]);

  return (
    <div className="flex min-h-screen bg-slate-50">
      <aside className="w-64 shrink-0 border-r border-slate-200 bg-slate-900 text-slate-100">
        <div className="border-b border-slate-800 px-5 py-4">
          <Link href="/dashboard" className="text-lg font-bold tracking-tight text-white">
            AI-FORGE
          </Link>
          <p className="text-xs text-slate-400">Agentic SDLC Platform</p>
        </div>
        <nav className="space-y-1 p-3">
          {GLOBAL_NAV.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition ${
                  active
                    ? "bg-indigo-600 text-white"
                    : "text-slate-300 hover:bg-slate-800 hover:text-white"
                }`}
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </Link>
            );
          })}
        </nav>
        <div className="mt-auto p-3">
          <button
            type="button"
            onClick={() => {
              clearStoredSession();
              router.push("/login");
            }}
            className="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm text-slate-300 hover:bg-slate-800 hover:text-white"
          >
            <LogOut className="h-4 w-4" />
            Sign Out
          </button>
        </div>
      </aside>

      <div className="flex flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-4">
          <h1 className="text-xl font-semibold text-slate-900">{title}</h1>
          <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-medium text-emerald-700">
            Human-Controlled SDLC
          </span>
        </header>
        <main className="flex-1 p-6">{children}</main>
      </div>
    </div>
  );
}
