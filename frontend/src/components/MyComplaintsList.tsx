"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { GrievanceListItem } from "@/lib/types";
import { categoryLabel, formatDateTime, PRIORITY_STYLES, STATUS_STYLES, statusLabel } from "@/lib/format";

export function MyComplaintsList() {
  const [items, setItems] = useState<GrievanceListItem[] | null>(null);

  useEffect(() => {
    api.listGrievances().then(setItems).catch(() => setItems([]));
  }, []);

  if (items === null) return null;
  if (items.length === 0) return null;

  return (
    <div className="mt-10">
      <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Your complaints</h2>
      <div className="mt-3 space-y-3">
        {items.map((g) => (
          <Link
            key={g.id}
            href={`/complaint/${g.id}`}
            className="block rounded-none border border-slate-200 bg-white p-4 transition-colors hover:border-indigo-300 hover:bg-indigo-50/30"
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
            <div className="mt-2 text-xs text-slate-400">Submitted {formatDateTime(g.created_at)}</div>
          </Link>
        ))}
      </div>
    </div>
  );
}
