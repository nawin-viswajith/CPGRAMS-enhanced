"use client";

import { useAuth } from "@/lib/auth-context";

export function SessionExpiryBanner() {
  const { me, sessionExpiringSoon, refresh } = useAuth();
  if (!me || !sessionExpiringSoon) return null;

  return (
    <div className="border-b border-amber-200 bg-amber-50">
      <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-2 px-4 py-2 text-sm text-amber-800 sm:px-6">
        <span>🔐 Your session is about to expire. Any complaint draft you&apos;re working on is saved automatically.</span>
        <button onClick={() => refresh()} className="font-medium underline underline-offset-2">
          Continue session
        </button>
      </div>
    </div>
  );
}
