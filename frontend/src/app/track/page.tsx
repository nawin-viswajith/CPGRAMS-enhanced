"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { api, ApiError } from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";

export default function TrackPage() {
  const router = useRouter();
  const [code, setCode] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const handleLookup = async () => {
    setError(null);
    if (!code.trim()) return;
    setBusy(true);
    try {
      const g = await api.getGrievanceByCode(code.trim());
      router.push(`/complaint/${g.id}`);
    } catch (e) {
      setError(
        e instanceof ApiError && e.status === 404
          ? "No complaint found with that reference number."
          : "You need to be signed in as the citizen who filed this complaint to view it."
      );
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto max-w-lg">
      <nav className="mb-2 text-xs text-slate-400">Home / View Status</nav>
      <Card>
        <h1 className="text-lg font-semibold text-slate-900">View Status</h1>
        <p className="mt-1 text-xs text-slate-500">
          Fields marked with <span className="text-red-500">*</span> are mandatory.
        </p>

        <div className="mt-5 space-y-3">
          <div>
            <label className="mb-1 block text-sm font-medium text-slate-700">
              Registration Number <span className="text-red-500">*</span>
            </label>
            <input
              value={code}
              onChange={(e) => setCode(e.target.value)}
              placeholder="e.g. CPG-2026-00021"
              className="w-full rounded-none border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
            />
          </div>

          <p className="rounded-none bg-indigo-50 px-3 py-2 text-xs text-indigo-700">
            No separate grievance password needed — your signed-in session already verifies your identity.
          </p>

          <Button className="w-full" onClick={handleLookup} loading={busy}>
            View Status
          </Button>
          {error && <p className="text-sm text-red-600">{error}</p>}
        </div>
      </Card>

      <p className="mt-4 text-center text-xs text-slate-400">
        Don&apos;t have a reference number yet?{" "}
        <a href="/lodge" className="text-indigo-700 underline">Lodge a new grievance</a>, or see all your
        complaints from the <a href="/" className="text-indigo-700 underline">home page</a> once signed in.
      </p>
    </div>
  );
}
