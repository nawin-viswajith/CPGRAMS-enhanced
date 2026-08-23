"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";

export default function LodgeLayout({ children }: { children: React.ReactNode }) {
  const { me, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !me) {
      sessionStorage.setItem("post_login_redirect", "/lodge");
      router.push("/login");
    }
  }, [loading, me, router]);

  if (loading || !me) {
    return <p className="text-center text-slate-400">Loading…</p>;
  }

  return <>{children}</>;
}
