"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { useLanguage } from "@/lib/i18n";
import { api } from "@/lib/api";
import type { PlatformStats } from "@/lib/types";
import { MyComplaintsList } from "@/components/MyComplaintsList";

const OFFICER_ROLES = new Set(["GRIEVANCE_OFFICER", "SUPERVISOR", "VERIFICATION_AGENT", "OFFICER"]);

function StatTile({ value, label }: { value: string; label: string }) {
  return (
    <div className="text-center">
      <div className="text-2xl font-semibold text-white sm:text-3xl">{value}</div>
      <div className="mt-1 text-xs text-indigo-200 sm:text-sm">{label}</div>
    </div>
  );
}

export default function HomePage() {
  const { me } = useAuth();
  const { t } = useLanguage();
  const [stats, setStats] = useState<PlatformStats | null>(null);
  const isOfficer = me?.user.role && OFFICER_ROLES.has(me.user.role);

  useEffect(() => {
    api.getStats().then(setStats).catch(() => setStats(null));
  }, []);

  const ACTION_CARDS = [
    { href: "/lodge", icon: "📝", title: t("cardLodgeTitle"), desc: t("cardLodgeDesc") },
    { href: "/track", icon: "🔍", title: t("cardStatusTitle"), desc: t("cardStatusDesc") },
    { href: "/departments", icon: "🏛", title: t("cardDeptTitle"), desc: t("cardDeptDesc") },
  ];

  if (isOfficer) {
    return (
      <div className="mx-auto max-w-xl rounded-none border border-slate-200 bg-white p-8 text-center">
        <p className="text-slate-700">
          You&apos;re signed in as <strong>{me!.user.name}</strong> ({me!.user.role.replace(/_/g, " ")}).
        </p>
        <Link
          href="/officer/dashboard"
          className="mt-4 inline-block rounded-none bg-indigo-700 px-5 py-2.5 font-medium text-white hover:bg-indigo-800"
        >
          Go to your dashboard
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Hero */}
      <section className="overflow-hidden rounded-none bg-gradient-to-br from-indigo-700 to-indigo-900 px-6 py-10 text-center text-white sm:px-10">
        <h1 className="text-2xl font-bold sm:text-3xl">{t("heroTitle")}</h1>
        <p className="mx-auto mt-2 max-w-xl text-sm text-indigo-100 sm:text-base">{t("heroSubtitle")}</p>
        <Link
          href="/lodge"
          className="mt-6 inline-block rounded-none bg-white px-6 py-3 font-semibold text-indigo-800 shadow-sm hover:bg-indigo-50"
        >
          {t("lodgePublicGrievance")}
        </Link>

        {stats && (
          <div className="mx-auto mt-8 grid max-w-lg grid-cols-3 gap-4 border-t border-indigo-500/50 pt-6">
            <StatTile value={String(stats.total_grievances)} label={t("statRegistered")} />
            <StatTile value={String(stats.resolved_grievances)} label={t("statResolved")} />
            <StatTile value={String(stats.organizations_count)} label={t("statOrgs")} />
          </div>
        )}
      </section>

      {/* Action cards */}
      <section className="grid gap-4 sm:grid-cols-3">
        {ACTION_CARDS.map((card) => (
          <Link
            key={card.href}
            href={card.href}
            className="rounded-none border border-slate-200 bg-white p-5 text-center shadow-sm transition-colors hover:border-indigo-300 hover:bg-indigo-50/30"
          >
            <div className="text-3xl">{card.icon}</div>
            <div className="mt-2 font-semibold text-slate-900">{card.title}</div>
            <p className="mt-1 text-sm text-slate-500">{card.desc}</p>
          </Link>
        ))}
      </section>

      {me && <MyComplaintsList />}

      <section className="rounded-none border border-slate-200 bg-slate-50 p-5 text-sm text-slate-500">
        <strong className="text-slate-700">About this platform:</strong> GrievanceLens is a hackathon
        prototype inspired by CPGRAMS (the Centralised Public Grievance Redress and Monitoring System). It
        is <strong>not an official Government of India website</strong> and is not affiliated with
        pgportal.gov.in. Government organisation data shown here is sourced from the public{" "}
        <a href="https://igod.gov.in" target="_blank" rel="noreferrer" className="underline">
          Integrated Government Online Directory
        </a>{" "}
        — see <Link href="/departments" className="underline">Departments</Link> for provenance details.
        All officer identities and case histories are synthetic demo data. The nav bar and this page
        translate into Hindi/Tamil/Telugu; the rest of the site remains English-only for this prototype.
      </section>
    </div>
  );
}
