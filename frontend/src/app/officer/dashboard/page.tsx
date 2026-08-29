"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { OfficerDashboardOut } from "@/lib/types";
import { categoryLabel, formatDateTime, PRIORITY_STYLES, STATUS_STYLES, statusLabel } from "@/lib/format";
import { Card } from "@/components/ui/Card";

const STAT_TILES = [
  { key: "critical", label: "Critical" },
  { key: "due_today", label: "Due today" },
  { key: "overdue", label: "Overdue" },
  { key: "transfer_requests", label: "Transfer requests" },
  { key: "evidence_awaiting_review", label: "Evidence pending" },
  { key: "disputes_open", label: "Disputes open" },
] as const;

export default function OfficerDashboardPage() {
  const [data, setData] = useState<OfficerDashboardOut | null>(null);

  useEffect(() => { api.officerDashboard().then(setData); }, []);

  if (!data) return <p className="text-center text-slate-400">Loading…</p>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">Officer dashboard</h1>
        <p className="text-sm text-slate-500">Cases requiring your attention.</p>
      </div>

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        {STAT_TILES.map((tile) => {
          const urgent = tile.key === "overdue" && data[tile.key] > 0;
          return (
            <div
              key={tile.key}
              className={`rounded-none border p-4 text-center ${
                urgent ? "border-red-300 bg-red-50" : "border-slate-200 bg-white"
              }`}
            >
              <div className={`text-2xl font-semibold ${urgent ? "text-red-700" : "text-slate-900"}`}>
                {urgent && "⚠ "}{data[tile.key]}
              </div>
              <div className={`mt-1 text-xs ${urgent ? "text-red-600" : "text-slate-500"}`}>{tile.label}</div>
            </div>
          );
        })}
      </div>

      <Card>
        <div className="space-y-2">
          {data.cases.length === 0 && <p className="text-sm text-slate-400">No open cases assigned to you.</p>}
          {data.cases.map((g) => (
            <Link
              key={g.id}
              href={`/officer/case/${g.id}`}
              className={`block rounded-none border p-3 transition-colors hover:border-indigo-300 hover:bg-indigo-50/30 ${
                g.sla_violated ? "border-red-200 bg-red-50/40" : "border-slate-200"
              }`}
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <div className="font-medium text-slate-900">{g.code}</div>
                  <div className="text-sm text-slate-500">
                    {categoryLabel(g.category)} {g.locality && `· ${g.locality}`}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {g.sla_violated && (
                    <span className="rounded-none border border-red-300 bg-red-100 px-2.5 py-0.5 text-xs font-semibold text-red-700">
                      ⚠ OVERDUE
                    </span>
                  )}
                  <span className={`rounded-none border px-2.5 py-0.5 text-xs font-medium ${PRIORITY_STYLES[g.priority] || ""}`}>
                    {g.priority}
                  </span>
                  <span className={`rounded-none border px-2.5 py-0.5 text-xs font-medium ${STATUS_STYLES[g.status] || ""}`}>
                    {statusLabel(g.status)}
                  </span>
                </div>
              </div>
              <div className="mt-1 text-xs text-slate-400">
                Severity {g.severity_score}/100 ·{" "}
                <span className={g.sla_violated ? "font-medium text-red-600" : ""}>
                  Due {formatDateTime(g.deadline_at)}
                </span>
              </div>
            </Link>
          ))}
        </div>
      </Card>
    </div>
  );
}
