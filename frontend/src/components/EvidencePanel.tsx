"use client";

import { useEffect, useRef, useState } from "react";
import { api, ApiError } from "@/lib/api";
import type { EvidenceOut } from "@/lib/types";
import { formatDateTime } from "@/lib/format";
import { Button } from "@/components/ui/Button";
import { Card, CardTitle } from "@/components/ui/Card";

export function EvidencePanel({
  grievanceId, officerMode = false, onChanged, refreshKey,
}: { grievanceId: string; officerMode?: boolean; onChanged?: () => void; refreshKey?: number }) {
  const [items, setItems] = useState<EvidenceOut[] | null>(null);
  const [description, setDescription] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  const load = () => api.listEvidence(grievanceId).then(setItems).catch(() => setItems([]));

  useEffect(() => { load(); }, [grievanceId, refreshKey]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleUpload = async () => {
    setError(null);
    const file = fileRef.current?.files?.[0];
    if (!file) {
      setError("Choose a file to upload.");
      return;
    }
    setUploading(true);
    try {
      await api.uploadEvidence(grievanceId, file, description);
      setDescription("");
      if (fileRef.current) fileRef.current.value = "";
      await load();
      onChanged?.();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Upload failed.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <Card>
      <CardTitle>Resolution evidence</CardTitle>
      <p className="mt-1 text-sm text-slate-500">
        {officerMode
          ? "Upload proof that the reported problem was actually fixed. Our AI Resolution Verifier checks it against the complaint before the case can close."
          : "Proof submitted by the responsible department, and whether it actually demonstrates the problem was fixed."}
      </p>

      <div className="mt-4 space-y-3">
        {items === null && <p className="text-sm text-slate-400">Loading…</p>}
        {items?.length === 0 && <p className="text-sm text-slate-400">No evidence submitted yet.</p>}
        {items?.map((ev) => (
          <div key={ev.id} className="rounded-none border border-slate-200 p-3">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2 text-sm font-medium text-slate-800">
                📎 {ev.file_name}
              </div>
              <span className="text-xs text-slate-400">{formatDateTime(ev.created_at)}</span>
            </div>
            {ev.description && <p className="mt-1 text-sm text-slate-600">{ev.description}</p>}
            {ev.latest_review && (
              <div
                className={`mt-2 rounded-none px-3 py-2 text-sm ${
                  ev.latest_review.valid ? "bg-green-50 text-green-800" : "bg-red-50 text-red-800"
                }`}
              >
                <div className="font-medium">
                  {ev.latest_review.valid ? "✓ Resolution verified" : "❌ Resolution not verified"}
                  <span className="ml-2 font-normal opacity-75">
                    Relevance {ev.latest_review.relevance_score}/100
                  </span>
                </div>
                <p className="mt-0.5">{ev.latest_review.reason}</p>
                {ev.latest_review.missing_requirements.length > 0 && (
                  <ul className="mt-1 list-inside list-disc text-xs opacity-90">
                    {ev.latest_review.missing_requirements.map((m) => <li key={m}>{m}</li>)}
                  </ul>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {officerMode && (
        <div className="mt-5 space-y-2 rounded-none border border-dashed border-slate-300 p-3">
          <input ref={fileRef} type="file" accept=".pdf,.png,.jpg,.jpeg,.webp,.txt" className="text-sm" />
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Describe the action taken (helps the AI verifier, but the file content is what actually gets checked)"
            rows={2}
            className="w-full rounded-none border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
          />
          {error && <p className="text-sm text-red-600">{error}</p>}
          <Button onClick={handleUpload} loading={uploading} size="sm">Submit evidence</Button>
        </div>
      )}
    </Card>
  );
}
