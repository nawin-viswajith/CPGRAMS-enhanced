"use client";

import { use, useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import type { GrievanceOut } from "@/lib/types";
import {
  categoryLabel, formatCountdown, formatDateTime, PRIORITY_STYLES, STATUS_STYLES, statusLabel,
} from "@/lib/format";
import { Card, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Timeline } from "@/components/Timeline";
import { EvidencePanel } from "@/components/EvidencePanel";

export default function CitizenCaseView({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [g, setG] = useState<GrievanceOut | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [refreshKey, setRefreshKey] = useState(0);
  const [disputeOpen, setDisputeOpen] = useState(false);
  const [disputeReason, setDisputeReason] = useState("");
  const [disputeBusy, setDisputeBusy] = useState(false);
  const [disputeResult, setDisputeResult] = useState<string | null>(null);

  const load = () => api.getGrievance(id).then(setG).catch((e) => setError(e instanceof ApiError ? e.message : "Could not load this complaint."));

  useEffect(() => { load(); }, [id, refreshKey]); // eslint-disable-line react-hooks/exhaustive-deps

  if (error) return <p className="mx-auto max-w-2xl rounded-none border border-red-200 bg-red-50 p-4 text-red-700">{error}</p>;
  if (!g) return <p className="text-center text-slate-400">Loading…</p>;

  const canDispute = g.status === "RESOLVED";
  const notActionable = g.status === "CLOSED_NOT_A_GRIEVANCE";

  const submitDispute = async () => {
    setDisputeBusy(true);
    try {
      const result = await api.disputeGrievance(g.id, disputeReason);
      setDisputeResult(result.decision_reason);
      setDisputeOpen(false);
      setDisputeReason("");
      setRefreshKey((k) => k + 1);
    } catch (e) {
      setDisputeResult(e instanceof ApiError ? e.message : "Could not submit dispute.");
    } finally {
      setDisputeBusy(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <Card>
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <div className="text-xs font-medium uppercase tracking-wide text-slate-400">{g.code}</div>
            <h1 className="mt-0.5 text-xl font-semibold text-slate-900">{categoryLabel(g.category)}</h1>
            {g.sub_category && <p className="text-sm text-slate-500">{g.sub_category}</p>}
          </div>
          <div className="flex flex-wrap gap-2">
            <span className={`rounded-none border px-2.5 py-1 text-xs font-medium ${PRIORITY_STYLES[g.priority] || ""}`}>
              {g.priority} priority
            </span>
            <span className={`rounded-none border px-2.5 py-1 text-xs font-medium ${STATUS_STYLES[g.status] || ""}`}>
              {statusLabel(g.status)}
            </span>
          </div>
        </div>

        <p className="mt-4 rounded-none bg-slate-50 p-3 text-sm text-slate-700">&ldquo;{g.citizen_text}&rdquo;</p>

        {g.sensitive_mode && (
          <p className="mt-3 inline-flex items-center gap-1.5 rounded-none bg-purple-50 px-3 py-1 text-xs font-medium text-purple-700">
            🛡 Sensitive Mode — your identity is protected from the responding agency
          </p>
        )}
      </Card>

      {notActionable ? (
        <Card className="border-amber-200 bg-amber-50">
          <CardTitle className="text-amber-900">Why wasn&apos;t this treated as a grievance?</CardTitle>
          <p className="mt-2 text-sm text-amber-800">
            {g.resolution_summary || "This submission did not qualify as an actionable public-service grievance."}
          </p>
          <p className="mt-3 text-sm text-amber-800">
            No department was assigned and no action is required. If you believe this was closed in error, please
            re-submit with more specific details about the problem, its location, and how it affects you.
          </p>
        </Card>
      ) : (
        <>
          <Card>
            <CardTitle>Who is responsible, and why?</CardTitle>
            <div className="mt-3 grid gap-3 sm:grid-cols-2">
              <div className="rounded-none border border-indigo-200 bg-indigo-50 p-3">
                <div className="text-xs font-medium uppercase tracking-wide text-indigo-500">Primary owner</div>
                <div className="mt-0.5 font-medium text-indigo-900">
                  {g.primary_organization?.name || "Not yet determined"}
                </div>
              </div>
              {g.supporting_organizations.length > 0 && (
                <div className="rounded-none border border-slate-200 bg-slate-50 p-3">
                  <div className="text-xs font-medium uppercase tracking-wide text-slate-500">Supporting / dependency</div>
                  <div className="mt-0.5 font-medium text-slate-800">
                    {g.supporting_organizations.map((o) => o.name).join(", ")}
                  </div>
                </div>
              )}
            </div>
            {g.responsibility_reason && <p className="mt-3 text-sm text-slate-600">{g.responsibility_reason}</p>}
            {!g.responsibility_confident && (
              <p className="mt-2 rounded-none bg-amber-50 px-3 py-2 text-sm text-amber-800">
                ⚠ We couldn&apos;t confidently match this to a known responsibility record — a grievance officer will
                verify this manually rather than us guessing.
              </p>
            )}
          </Card>

          <Card>
            <CardTitle>When must action happen?</CardTitle>
            <div className="mt-3 flex flex-wrap items-center gap-4">
              <div>
                <div className="text-2xl font-semibold text-slate-900">{g.sla_hours}h</div>
                <div className="text-xs text-slate-500">response deadline</div>
              </div>
              <div className="h-10 w-px bg-slate-200" />
              <div>
                <div className={`text-sm font-medium ${g.sla_violated ? "text-red-600" : "text-slate-700"}`}>
                  {formatCountdown(g.time_remaining_seconds)}
                </div>
                <div className="text-xs text-slate-500">due {formatDateTime(g.deadline_at)}</div>
              </div>
            </div>
            {g.severity_breakdown.length > 0 && (
              <div className="mt-4">
                <div className="text-xs font-medium uppercase tracking-wide text-slate-500">
                  Why this priority? (severity {g.severity_score}/100)
                </div>
                <ul className="mt-2 space-y-1 text-sm text-slate-600">
                  {g.severity_breakdown.map((f) => (
                    <li key={f.factor} className="flex justify-between gap-2 rounded-none bg-slate-50 px-3 py-1.5">
                      <span>{f.description}</span>
                      <span className="flex-none font-medium text-slate-800">+{f.points}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </Card>

          <EvidencePanel grievanceId={g.id} refreshKey={refreshKey} />

          <Card className="bg-slate-50">
            <CardTitle className="text-sm">What happens if they don&apos;t act?</CardTitle>
            <ol className="mt-2 list-decimal space-y-1 pl-5 text-sm text-slate-600">
              <li>The assigned grievance officer is notified when the deadline is close.</li>
              <li>If the deadline is missed, a follow-up deadline is created and logged.</li>
              <li>The supervisor is escalated to if the case remains unresolved.</li>
              <li>Repeated department-to-department transfers are blocked, not allowed to happen silently.</li>
            </ol>
          </Card>
        </>
      )}

      <Timeline grievanceId={g.id} refreshKey={refreshKey} />

      {canDispute && (
        <Card>
          <CardTitle>Not satisfied with this resolution?</CardTitle>
          <p className="mt-1 text-sm text-slate-500">
            You don&apos;t need to file a new complaint — disputing keeps this case open for independent review.
          </p>
          {!disputeOpen ? (
            <Button variant="danger" className="mt-3" onClick={() => setDisputeOpen(true)}>
              I disagree — this is not resolved
            </Button>
          ) : (
            <div className="mt-3 space-y-2">
              <textarea
                value={disputeReason}
                onChange={(e) => setDisputeReason(e.target.value)}
                placeholder="Tell us why this isn't actually resolved…"
                rows={3}
                className="w-full rounded-none border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
              />
              <div className="flex gap-2">
                <Button variant="danger" onClick={submitDispute} loading={disputeBusy} disabled={disputeReason.trim().length < 5}>
                  Submit dispute
                </Button>
                <Button variant="ghost" onClick={() => setDisputeOpen(false)}>Cancel</Button>
              </div>
            </div>
          )}
          {disputeResult && (
            <p className="mt-3 rounded-none bg-slate-50 px-3 py-2 text-sm text-slate-700">{disputeResult}</p>
          )}
        </Card>
      )}
    </div>
  );
}
