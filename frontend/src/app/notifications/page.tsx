"use client";

import { useQuery } from "@tanstack/react-query";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api-client";

export default function NotificationsPage() {
  const { data } = useQuery({
    queryKey: ["notifications"],
    queryFn: () =>
      apiFetch<Array<{ id: string; title: string; body: string; is_read: boolean; created_at: string }>>(
        "/notifications",
      ),
  });

  return (
    <AppShell title="Notifications">
      <div className="divide-y divide-slate-200 rounded-xl border border-slate-200 bg-white">
        {data?.length ? (
          data.map((n) => (
            <div key={n.id} className="p-4">
              <p className="font-medium text-slate-900">{n.title}</p>
              <p className="mt-1 text-sm text-slate-600">{n.body}</p>
            </div>
          ))
        ) : (
          <p className="p-5 text-sm text-slate-500">No notifications recorded.</p>
        )}
      </div>
    </AppShell>
  );
}
