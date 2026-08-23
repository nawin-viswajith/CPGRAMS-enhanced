"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";

const OFFICER_ROLES = new Set(["GRIEVANCE_OFFICER", "SUPERVISOR", "VERIFICATION_AGENT", "OFFICER"]);

export default function OfficerLayout({ children }: { children: React.ReactNode }) {
  const { me, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && (!me || !OFFICER_ROLES.has(me.user.role))) {
      router.push("/login");
    }
  }, [loading, me, router]);

  if (loading || !me || !OFFICER_ROLES.has(me.user.role)) {
    return <p className="text-center text-slate-400">Loading…</p>;
  }

  return <>{children}</>;
}
