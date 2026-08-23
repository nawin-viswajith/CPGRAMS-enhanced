"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { LANGUAGES, useLanguage, type LangCode } from "@/lib/i18n";

const OFFICER_ROLES = new Set(["GRIEVANCE_OFFICER", "SUPERVISOR", "VERIFICATION_AGENT", "OFFICER"]);
const FONT_SCALE_KEY = "grievancelens_font_scale";
const MIN_SCALE = 0.85;
const MAX_SCALE = 1.3;
const DEFAULT_SCALE = 1;

export function TopNav() {
  const { me, loading, logout } = useAuth();
  const { lang, setLang, t } = useLanguage();
  const router = useRouter();
  const pathname = usePathname();
  const [fontScale, setFontScale] = useState(DEFAULT_SCALE);

  // Font-zoom must scale the ROOT font-size — Tailwind's `text-sm` etc. are
  // rem-based (relative to <html>), so scaling anything lower in the tree
  // has no effect on them. Persisted so it survives client-side navigation
  // and reloads.
  useEffect(() => {
    const saved = Number(localStorage.getItem(FONT_SCALE_KEY));
    if (saved && saved >= MIN_SCALE && saved <= MAX_SCALE) {
      setFontScale(saved);
      document.documentElement.style.fontSize = `${saved * 100}%`;
    }
  }, []);

  const applyFontScale = (next: number) => {
    const clamped = Math.min(MAX_SCALE, Math.max(MIN_SCALE, next));
    setFontScale(clamped);
    document.documentElement.style.fontSize = `${clamped * 100}%`;
    localStorage.setItem(FONT_SCALE_KEY, String(clamped));
  };

  const handleSkipToMain = (e: React.MouseEvent) => {
    e.preventDefault();
    const target = document.getElementById("main-content");
    target?.focus();
    target?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  const handleLogout = async () => {
    await logout();
    router.push("/");
  };

  const isOfficer = me?.user.role && OFFICER_ROLES.has(me.user.role);

  const CITIZEN_NAV = [
    { href: "/", label: t("home") },
    { href: "/lodge", label: t("lodgeGrievance") },
    { href: "/track", label: t("viewStatus") },
    { href: "/departments", label: t("departments") },
    { href: "/redress-process", label: t("redressProcess") },
  ];

  return (
    <header>
      {/* Utility bar */}
      <div className="bg-slate-900 text-slate-300">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-1.5 text-xs sm:px-6">
          <a href="#main-content" onClick={handleSkipToMain} className="hover:text-white">
            {t("skipToMain")}
          </a>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-1">
              <span className="mr-1 hidden sm:inline">{t("textSize")}</span>
              <button
                onClick={() => applyFontScale(fontScale - 0.1)}
                className="rounded px-1.5 hover:bg-slate-700"
                aria-label="Decrease text size"
              >
                A-
              </button>
              <button
                onClick={() => applyFontScale(DEFAULT_SCALE)}
                className="rounded px-1.5 hover:bg-slate-700"
                aria-label="Reset text size"
              >
                A
              </button>
              <button
                onClick={() => applyFontScale(fontScale + 0.1)}
                className="rounded px-1.5 hover:bg-slate-700"
                aria-label="Increase text size"
              >
                A+
              </button>
            </div>
            <select
              value={lang}
              onChange={(e) => setLang(e.target.value as LangCode)}
              className="rounded border border-slate-600 bg-slate-800 px-1.5 py-0.5 text-xs text-slate-200"
              aria-label="Select language"
            >
              {LANGUAGES.map((l) => (
                <option key={l.code} value={l.code}>{l.label}</option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Brand row */}
      <div className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
          <Link href="/" className="flex items-center gap-3">
            <span className="flex h-11 w-11 items-center justify-center rounded-none bg-indigo-700 text-base font-bold text-white">
              GL
            </span>
            <span>
              <span className="block text-lg font-semibold leading-tight tracking-tight text-slate-900">
                GrievanceLens
              </span>
              <span className="block text-xs leading-tight text-slate-500">{t("tagline")}</span>
            </span>
          </Link>

          <div className="flex items-center gap-3 text-sm">
            {!loading && !me && (
              <Link href="/login" className="rounded-none bg-indigo-700 px-4 py-2 font-medium text-white hover:bg-indigo-800">
                {t("signInRegister")}
              </Link>
            )}
            {!loading && me && (
              <div className="flex items-center gap-3">
                <div className="text-right leading-tight">
                  <div className="font-medium text-slate-800">{me.user.name}</div>
                  <div className="text-xs text-slate-500">{me.user.role.replace(/_/g, " ")}</div>
                </div>
                <button
                  onClick={handleLogout}
                  className="rounded-none border border-slate-300 px-3 py-1.5 text-slate-600 hover:bg-slate-50"
                >
                  {t("signOut")}
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Main nav */}
      {!isOfficer ? (
        <nav className="border-b border-indigo-800 bg-indigo-700">
          <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-1 px-2 sm:px-6">
            {CITIZEN_NAV.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className={`px-3 py-2.5 text-sm font-medium transition-colors ${
                  pathname === item.href ? "bg-indigo-800 text-white" : "text-indigo-100 hover:bg-indigo-800 hover:text-white"
                }`}
              >
                {item.label}
              </Link>
            ))}
          </div>
        </nav>
      ) : (
        <nav className="border-b border-indigo-800 bg-indigo-700">
          <div className="mx-auto flex max-w-6xl items-center gap-1 px-2 sm:px-6">
            <Link
              href="/officer/dashboard"
              className={`px-3 py-2.5 text-sm font-medium transition-colors ${
                pathname === "/officer/dashboard" ? "bg-indigo-800 text-white" : "text-indigo-100 hover:bg-indigo-800 hover:text-white"
              }`}
            >
              {t("dashboard")}
            </Link>
          </div>
        </nav>
      )}
    </header>
  );
}
