"use client";

import { useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import type { OrganizationBrief, TransferChecklist, TransferOut } from "@/lib/types";
import { formatDateTime } from "@/lib/format";
import { Button } from "@/components/ui/Button";
import { Card, CardTitle } from "@/components/ui/Card";

const EMPTY_CHECKLIST: TransferChecklist = {
  current_org_confirmed_non_responsible: false,
  target_org_confirmed_responsible: false,
  jurisdiction_matches: false,
  reason_provided: false,
  supporting_evidence_provided: false,
};

const CHECKLIST_LABELS: [keyof TransferChecklist, string][] = [
  ["jurisdiction_matches", "Jurisdiction confirmed for the target organisation"],
  ["current_org_confirmed_non_responsible", "Current organisation confirmed non-responsibility"],
  ["target_org_confirmed_responsible", "Target organisation confirmed responsible"],
  ["reason_provided", "Transfer reason documented"],
  ["supporting_evidence_provided", "Supporting evidence attached (permit/work order, etc.)"],
];

export function TransferPanel({
  grievanceId, currentOrgId, onChanged,
}: { grievanceId: string; currentOrgId: string | null; onChanged?: () => void }) {
  const [orgs, setOrgs] = useState<OrganizationBrief[]>([]);
  const [history, setHistory] = useState<TransferOut[]>([]);
  const [toOrg, setToOrg] = useState("");
  const [reason, setReason] = useState("");
  const [checklist, setChecklist] = useState<TransferChecklist>(EMPTY_CHECKLIST);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastResult, setLastResult] = useState<TransferOut | null>(null);

  const loadHistory = () => api.listTransfers(grievanceId).then(setHistory).catch(() => setHistory([]));

  useEffect(() => {
    api.listOrganizations().then(setOrgs).catch(() => setOrgs([]));
    loadHistory();
  }, [grievanceId]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleSubmit = async () => {
    setError(null);
    if (!toOrg || !reason.trim()) {
      setError("Choose a target organisation and provide a reason.");
      return;
    }
    setBusy(true);
    try {
      const result = await api.requestTransfer(grievanceId, toOrg, reason, checklist);
      setLastResult(result);
      setReason("");
      setChecklist(EMPTY_CHECKLIST);
      await loadHistory();
      onChanged?.();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Transfer request failed.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <Card>
      <CardTitle>Transfer request</CardTitle>
      <p className="mt-1 text-sm text-slate-500">
        Transfers are validated against the responsibility registry before they&apos;re allowed — a checklist
        alone doesn&apos;t guarantee approval.
      </p>

      <div className="mt-4 space-y-3">
        <div>
          <label className="mb-1 block text-xs font-medium text-slate-500">Transfer to</label>
          <select
            value={toOrg}
            onChange={(e) => setToOrg(e.target.value)}
            className="w-full rounded-none border border-slate-300 px-3 py-2 text-sm"
          >
            <option value="">Select organisation…</option>
            {orgs.filter((o) => o.id !== currentOrgId).map((o) => (
              <option key={o.id} value={o.id}>{o.name}</option>
            ))}
          </select>
        </div>

        <textarea
          value={reason}
          onChange={(e) => setReason(e.target.value)}
          placeholder="Reason for transfer…"
          rows={2}
          className="w-full rounded-none border border-slate-300 px-3 py-2 text-sm"
        />

        <div className="space-y-1.5 rounded-none bg-slate-50 p-3">
          {CHECKLIST_LABELS.map(([key, label]) => (
            <label key={key} className="flex items-center gap-2 text-sm text-slate-700">
              <input
                type="checkbox"
                checked={checklist[key]}
                onChange={(e) => setChecklist((c) => ({ ...c, [key]: e.target.checked }))}
                className="h-4 w-4 rounded border-slate-300 text-indigo-700 focus:ring-indigo-500"
              />
              {label}
            </label>
          ))}
        </div>

        {error && <p className="text-sm text-red-600">{error}</p>}
        <Button onClick={handleSubmit} loading={busy} size="sm">Submit transfer request</Button>

        {lastResult && (
          <div
            className={`rounded-none px-3 py-2 text-sm ${
              lastResult.status === "APPROVED" ? "bg-green-50 text-green-800" : "bg-red-50 text-red-800"
            }`}
          >
            <div className="font-medium">
              {lastResult.status === "APPROVED" ? "✓ Transfer approved" : "❌ TRANSFER BLOCKED"}
            </div>
            <p className="mt-0.5">{lastResult.ai_result.reason}</p>
            {lastResult.ai_result.missing_requirements.length > 0 && (
              <ul className="mt-1 list-inside list-disc text-xs opacity-90">
                {lastResult.ai_result.missing_requirements.map((m) => <li key={m}>{m}</li>)}
              </ul>
            )}
          </div>
        )}
      </div>

      {history.length > 0 && (
        <div className="mt-5">
          <div className="text-xs font-medium uppercase tracking-wide text-slate-500">Transfer history</div>
          <div className="mt-2 space-y-2">
            {history.map((t) => (
              <div key={t.id} className="rounded-none border border-slate-200 p-2 text-xs text-slate-600">
                <span className="font-medium">Attempt #{t.attempt_number}</span> — {t.status} · {formatDateTime(t.created_at)}
              </div>
            ))}
          </div>
        </div>
      )}
    </Card>
  );
}
