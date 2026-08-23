"use client";

import { use, useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import type { GrievanceOut } from "@/lib/types";
import { categoryLabel, formatCountdown, formatDateTime, PRIORITY_STYLES, STATUS_STYLES, statusLabel } from "@/lib/format";
import { Card, CardTitle } from "@/components/ui/Card";
import { Timeline } from "@/components/Timeline";
import { EvidencePanel } from "@/components/EvidencePanel";
import { TransferPanel } from "@/components/TransferPanel";

export default function OfficerCaseView({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [g, setG] = useState<GrievanceOut | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [refreshKey, setRefreshKey] = useState(0);

  const load = () =>
    api.getGrievance(id).then(setG).catch((e) => setError(e instanceof ApiError ? e.message : "Could not load this case."));

  useEffect(() => { load(); }, [id, refreshKey]); // eslint-disable-line react-hooks/exhaustive-deps

  if (error) return <p className="rounded-none border border-red-200 bg-red-50 p-4 text-red-700">{error}</p>;
  if (!g) return <p className="text-center text-slate-400">Loading…</p>;

  const bump = () => setRefreshKey((k) => k + 1);

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <Card>
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <div className="text-xs font-medium uppercase tracking-wide text-slate-400">{g.code}</div>
            <h1 className="mt-0.5 text-xl font-semibold text-slate-900">{categoryLabel(g.category)}</h1>
            <p className="text-sm text-slate-500">{g.locality}{g.district ? `, ${g.district}` : ""}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <span className={`rounded-none border px-2.5 py-1 text-xs font-medium ${PRIORITY_STYLES[g.priority] || ""}`}>
              {g.priority}
            </span>
            <span className={`rounded-none border px-2.5 py-1 text-xs font-medium ${STATUS_STYLES[g.status] || ""}`}>
              {statusLabel(g.status)}
            </span>
          </div>
        </div>

        <p className="mt-4 rounded-none bg-slate-50 p-3 text-sm text-slate-700">&ldquo;{g.citizen_text}&rdquo;</p>

        <div className="mt-3 flex flex-wrap items-center gap-3 text-sm">
          <span className="rounded-none bg-purple-50 px-3 py-1 text-xs font-medium text-purple-700">
            {g.sensitive_mode ? "🛡 Citizen identity: PROTECTED" : "Citizen identity: standard"}
          </span>
          <span className="text-slate-400">AI classification confidence: {g.classification_confidence != null ? `${Math.round(g.classification_confidence * 100)}%` : "—"} ({g.classification_source})</span>
        </div>
      </Card>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardTitle>Responsibility</CardTitle>
          <div className="mt-2 space-y-2 text-sm">
            <div><span className="text-slate-500">Primary:</span> <span className="font-medium text-slate-800">{g.primary_organization?.name || "Unconfirmed"}</span></div>
            {g.supporting_organizations.length > 0 && (
              <div><span className="text-slate-500">Supporting:</span> <span className="font-medium text-slate-800">{g.supporting_organizations.map((o) => o.name).join(", ")}</span></div>
            )}
            <p className="text-slate-500">{g.responsibility_reason}</p>
            {g.required_evidence.length > 0 && (
              <div>
                <div className="text-xs font-medium uppercase tracking-wide text-slate-400">Required evidence</div>
                <ul className="list-inside list-disc text-slate-600">
                  {g.required_evidence.map((r) => <li key={r}>{r}</li>)}
                </ul>
              </div>
            )}
          </div>
        </Card>

        <Card>
          <CardTitle>Severity &amp; SLA</CardTitle>
          <div className="mt-2 flex items-baseline gap-3">
            <span className="text-2xl font-semibold text-slate-900">{g.severity_score}/100</span>
            <span className={g.sla_violated ? "text-sm font-medium text-red-600" : "text-sm text-slate-500"}>
              {formatCountdown(g.time_remaining_seconds)}
            </span>
          </div>
          <p className="text-xs text-slate-400">Deadline: {formatDateTime(g.deadline_at)} · SLA {g.sla_hours}h</p>
          <ul className="mt-2 space-y-1 text-xs text-slate-600">
            {g.severity_breakdown.map((f) => (
              <li key={f.factor} className="flex justify-between gap-2 rounded bg-slate-50 px-2 py-1">
                <span>{f.description}</span><span className="font-medium">+{f.points}</span>
              </li>
            ))}
          </ul>
          <div className="mt-3 text-sm">
            <div><span className="text-slate-500">Assigned:</span> {g.assigned_officer ? `${g.assigned_officer.name} (${g.assigned_officer.designation})` : "—"}</div>
            <div><span className="text-slate-500">Supervisor:</span> {g.supervisor_officer ? `${g.supervisor_officer.name} (${g.supervisor_officer.designation})` : "—"}</div>
          </div>
        </Card>
      </div>

      <TransferPanel grievanceId={g.id} currentOrgId={g.primary_organization?.id ?? null} onChanged={bump} />
      <EvidencePanel grievanceId={g.id} officerMode refreshKey={refreshKey} onChanged={bump} />
      <Timeline grievanceId={g.id} refreshKey={refreshKey} />
    </div>
  );
}
