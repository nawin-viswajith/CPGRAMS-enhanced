"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { TimelineEventOut } from "@/lib/types";
import { formatDateTime } from "@/lib/format";
import { Card, CardTitle } from "@/components/ui/Card";

const ACTOR_STYLES: Record<string, string> = {
  CITIZEN: "bg-indigo-100 text-indigo-700",
  AI: "bg-purple-100 text-purple-700",
  SYSTEM: "bg-slate-200 text-slate-700",
  OFFICER: "bg-blue-100 text-blue-700",
  SUPERVISOR: "bg-blue-100 text-blue-700",
  HITL_REVIEWER: "bg-amber-100 text-amber-700",
};

const ACTOR_LABELS: Record<string, string> = {
  CITIZEN: "Citizen",
  AI: "AI",
  SYSTEM: "System",
  OFFICER: "Officer",
  SUPERVISOR: "Supervisor",
  HITL_REVIEWER: "Reviewer",
};

export function Timeline({ grievanceId, refreshKey }: { grievanceId: string; refreshKey?: number }) {
  const [events, setEvents] = useState<TimelineEventOut[] | null>(null);

  useEffect(() => {
    api.getTimeline(grievanceId).then(setEvents).catch(() => setEvents([]));
  }, [grievanceId, refreshKey]);

  return (
    <Card>
      <CardTitle>Case transparency timeline</CardTitle>
      <p className="mt-1 text-sm text-slate-500">Everything that has happened to this complaint, in order.</p>

      <div className="mt-4 space-y-0">
        {events === null && <p className="text-sm text-slate-400">Loading…</p>}
        {events?.map((e, i) => (
          <div key={e.id} className="relative flex gap-3 pb-5 last:pb-0">
            {i !== events.length - 1 && (
              <span className="absolute left-[15px] top-7 h-full w-px bg-slate-200" aria-hidden />
            )}
            <span
              className={`z-10 flex h-8 w-8 flex-none items-center justify-center rounded-none text-xs font-semibold ${
                ACTOR_STYLES[e.actor_type] || "bg-slate-200 text-slate-700"
              }`}
            >
              {(ACTOR_LABELS[e.actor_type] || e.actor_type).slice(0, 2)}
            </span>
            <div className="flex-1 pt-0.5">
              <div className="flex flex-wrap items-baseline gap-x-2">
                <span className="text-sm font-medium text-slate-800">
                  {ACTOR_LABELS[e.actor_type] || e.actor_type}
                  {e.actor_name ? ` — ${e.actor_name}` : ""}
                </span>
                <span className="text-xs text-slate-400">{formatDateTime(e.timestamp)}</span>
              </div>
              <p className="mt-0.5 text-sm text-slate-600">{e.description}</p>
              {e.confidence != null && (
                <p className="mt-0.5 text-xs text-slate-400">AI confidence: {Math.round(e.confidence * 100)}%</p>
              )}
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}
