"use client";

import { useEffect, useMemo, useState } from "react";
import { api } from "@/lib/api";
import type { OrganizationBrief } from "@/lib/types";
import { Card, CardSubtle, CardTitle } from "@/components/ui/Card";

const SOURCE_STYLES: Record<string, string> = {
  IGOD: "bg-green-50 text-green-700 border-green-200",
  PROTOTYPE_KNOWLEDGE: "bg-amber-50 text-amber-700 border-amber-200",
  MODELED: "bg-slate-100 text-slate-600 border-slate-200",
};

const SOURCE_LABELS: Record<string, string> = {
  IGOD: "IGOD (verified)",
  PROTOTYPE_KNOWLEDGE: "Real, not re-verified",
  MODELED: "Modeled / prototype",
};

export default function DepartmentsPage() {
  const [orgs, setOrgs] = useState<OrganizationBrief[]>([]);
  const [query, setQuery] = useState("");
  const [sourceFilter, setSourceFilter] = useState<string>("ALL");

  useEffect(() => {
    api.listOrganizations().then(setOrgs).catch(() => setOrgs([]));
  }, []);

  const orgById = useMemo(() => new Map(orgs.map((o) => [o.id, o])), [orgs]);

  const filtered = orgs.filter((o) => {
    if (sourceFilter !== "ALL" && o.source !== sourceFilter) return false;
    if (query && !o.name.toLowerCase().includes(query.toLowerCase())) return false;
    return true;
  });

  const counts = orgs.reduce<Record<string, number>>((acc, o) => {
    acc[o.source || "UNKNOWN"] = (acc[o.source || "UNKNOWN"] || 0) + 1;
    return acc;
  }, {});

  return (
    <div className="space-y-6">
      <div>
        <nav className="mb-2 text-xs text-slate-400">Home / Departments</nav>
        <h1 className="text-xl font-semibold text-slate-900">Government Organisation Directory</h1>
        <p className="mt-1 text-sm text-slate-500">
          Every organisation this platform can route a complaint to or through, with full provenance —
          {" "}{counts.IGOD || 0} live-verified from the{" "}
          <a href="https://igod.gov.in" target="_blank" rel="noreferrer" className="underline">
            Integrated Government Online Directory
          </a>
          , {counts.PROTOTYPE_KNOWLEDGE || 0} real but not independently re-verified this session, and{" "}
          {counts.MODELED || 0} modeled prototype civic bodies (IGOD has no municipal-level data — see below).
        </p>
      </div>

      <Card>
        <div className="flex flex-wrap items-center gap-3">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search by name…"
            className="flex-1 rounded-none border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
          />
          <select
            value={sourceFilter}
            onChange={(e) => setSourceFilter(e.target.value)}
            className="rounded-none border border-slate-300 px-3 py-2 text-sm"
          >
            <option value="ALL">All sources ({orgs.length})</option>
            <option value="IGOD">IGOD verified ({counts.IGOD || 0})</option>
            <option value="PROTOTYPE_KNOWLEDGE">Real, not re-verified ({counts.PROTOTYPE_KNOWLEDGE || 0})</option>
            <option value="MODELED">Modeled / prototype ({counts.MODELED || 0})</option>
          </select>
        </div>

        <div className="mt-4 max-h-[32rem] overflow-y-auto">
          <table className="w-full text-left text-sm">
            <thead className="sticky top-0 bg-white text-xs uppercase tracking-wide text-slate-400">
              <tr className="border-b border-slate-200">
                <th className="py-2 pr-2">Name</th>
                <th className="py-2 pr-2">Type</th>
                <th className="py-2 pr-2">Parent</th>
                <th className="py-2 pr-2">Website</th>
                <th className="py-2 pr-2">Source</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((o) => (
                <tr key={o.id} className="border-b border-slate-100 last:border-0">
                  <td className="py-2 pr-2 font-medium text-slate-800">{o.name}</td>
                  <td className="py-2 pr-2 text-slate-500">{o.organization_type.replace(/_/g, " ")}</td>
                  <td className="py-2 pr-2 text-slate-500">
                    {o.parent_organization_id ? orgById.get(o.parent_organization_id)?.name || "—" : "—"}
                  </td>
                  <td className="py-2 pr-2">
                    {o.official_website ? (
                      <a href={o.official_website} target="_blank" rel="noreferrer" className="text-indigo-700 underline">
                        {o.official_website.replace(/^https?:\/\//, "")}
                      </a>
                    ) : (
                      <span className="text-slate-400">—</span>
                    )}
                  </td>
                  <td className="py-2 pr-2">
                    <span className={`rounded-none border px-2 py-0.5 text-xs font-medium ${SOURCE_STYLES[o.source || ""] || ""}`}>
                      {SOURCE_LABELS[o.source || ""] || o.source}
                    </span>
                  </td>
                </tr>
              ))}
              {filtered.length === 0 && (
                <tr><td colSpan={5} className="py-6 text-center text-slate-400">No organisations match.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </Card>

      <Card className="bg-slate-50">
        <CardTitle className="text-sm">A note on this data</CardTitle>
        <CardSubtle>
          IGOD (the Integrated Government Online Directory) tells us which Union ministries and departments
          exist — it does not cover municipal-level bodies. Our demo scenario is owned by exactly that class
          of entity, so a small, clearly-labeled set of modeled civic bodies (municipal corporation,
          electricity board, traffic police, etc., for a fictional demo city) fills that gap. See
          docs/IGOD_DATA_INVESTIGATION.md in the repository for the full methodology.
        </CardSubtle>
      </Card>
    </div>
  );
}
