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
        {STAT_TILES.map((tile) => (
          <div key={tile.key} className="rounded-none border border-slate-200 bg-white p-4 text-center">
            <div className="text-2xl font-semibold text-slate-900">{data[tile.key]}</div>
            <div className="mt-1 text-xs text-slate-500">{tile.label}</div>
          </div>
        ))}
      </div>

      <Card>
        <div className="space-y-2">
          {data.cases.length === 0 && <p className="text-sm text-slate-400">No open cases assigned to you.</p>}
          {data.cases.map((g) => (
            <Link
              key={g.id}
              href={`/officer/case/${g.id}`}
              className="block rounded-none border border-slate-200 p-3 transition-colors hover:border-indigo-300 hover:bg-indigo-50/30"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <div className="font-medium text-slate-900">{g.code}</div>
                  <div className="text-sm text-slate-500">
                    {categoryLabel(g.category)} {g.locality && `· ${g.locality}`}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <span className={`rounded-none border px-2.5 py-0.5 text-xs font-medium ${PRIORITY_STYLES[g.priority] || ""}`}>
                    {g.priority}
                  </span>
                  <span className={`rounded-none border px-2.5 py-0.5 text-xs font-medium ${STATUS_STYLES[g.status] || ""}`}>
                    {statusLabel(g.status)}
                  </span>
                </div>
              </div>
              <div className="mt-1 text-xs text-slate-400">
                Severity {g.severity_score}/100 · Due {formatDateTime(g.deadline_at)}
              </div>
            </Link>
          ))}
        </div>
      </Card>
    </div>
  );
}
