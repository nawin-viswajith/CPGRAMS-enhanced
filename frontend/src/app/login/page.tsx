"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { api, ApiError } from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { Card, CardSubtle, CardTitle } from "@/components/ui/Card";

const OFFICER_PERSONAS = [
  { persona: "GRIEVANCE_OFFICER", label: "Grievance Officer", note: "Executive Engineer (Roads), Rajanagar Municipal Corporation" },
  { persona: "SUPERVISOR", label: "Supervisor", note: "Superintending Engineer, Roads Division" },
  { persona: "VERIFICATION_AGENT", label: "Verification Agent", note: "Grievance Cell — transfer & evidence oversight" },
];

export default function LoginPage() {
  const { loginDemo, refresh } = useAuth();
  const router = useRouter();
  const [mobile, setMobile] = useState("+91 90000 00001");
  const [otpSent, setOtpSent] = useState(false);
  const [otp, setOtp] = useState("");
  const [demoOtp, setDemoOtp] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState<string | null>(null);

  const afterLogin = () => {
    const next = sessionStorage.getItem("post_login_redirect") || "/";
    sessionStorage.removeItem("post_login_redirect");
    router.push(next);
  };

  const handleSendOtp = async () => {
    setError(null);
    setBusy("otp-request");
    try {
      const res = await api.requestOtp(mobile);
      setDemoOtp(res.demo_otp);
      setOtpSent(true);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not send OTP");
    } finally {
      setBusy(null);
    }
  };

  const handleVerifyOtp = async () => {
    setError(null);
    setBusy("otp-verify");
    try {
      await api.verifyOtp(mobile, otp, "Citizen");
      await refresh();
      afterLogin();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Incorrect OTP");
    } finally {
      setBusy(null);
    }
  };

  const handleDemo = async (persona: string) => {
    setError(null);
    setBusy(persona);
    try {
      await loginDemo(persona);
      if (persona === "CITIZEN") {
        afterLogin();
      } else {
        router.push("/officer/dashboard");
      }
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Sign-in failed");
    } finally {
      setBusy(null);
    }
  };

  return (
    <div className="mx-auto max-w-md space-y-6">
      <div className="text-center">
        <h1 className="text-2xl font-semibold text-slate-900">Welcome to GrievanceLens</h1>
        <p className="mt-1 text-sm text-slate-500">Sign in to report or track a complaint.</p>
      </div>

      <Card>
        <CardTitle>Citizen sign-in</CardTitle>
        <CardSubtle>This is a hackathon PoC — no real SMS is sent. Demo/synthetic accounts only.</CardSubtle>

        <div className="mt-4 space-y-3">
          <div>
            <label className="mb-1 block text-sm font-medium text-slate-700">Mobile number</label>
            <input
              value={mobile}
              onChange={(e) => setMobile(e.target.value)}
              className="w-full rounded-none border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
            />
          </div>

          {!otpSent ? (
            <Button className="w-full" onClick={handleSendOtp} loading={busy === "otp-request"}>
              Send OTP
            </Button>
          ) : (
            <>
              {demoOtp && (
                <p className="rounded-none bg-slate-50 px-3 py-2 text-xs text-slate-500">
                  Demo OTP (no SMS sent): <span className="font-mono font-semibold text-slate-700">{demoOtp}</span>
                </p>
              )}
              <div>
                <label className="mb-1 block text-sm font-medium text-slate-700">Enter OTP</label>
                <input
                  value={otp}
                  onChange={(e) => setOtp(e.target.value)}
                  className="w-full rounded-none border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                />
              </div>
              <Button className="w-full" onClick={handleVerifyOtp} loading={busy === "otp-verify"}>
                Verify &amp; continue
              </Button>
            </>
          )}

          <div className="relative py-1 text-center text-xs text-slate-400">
            <span className="relative bg-white px-2">OR</span>
            <div className="absolute inset-x-0 top-1/2 -z-10 border-t border-slate-200" />
          </div>

          <Button variant="secondary" className="w-full" onClick={() => handleDemo("CITIZEN")} loading={busy === "CITIZEN"}>
            Continue with Demo Citizen Account
          </Button>
        </div>
      </Card>

      {error && (
        <p className="rounded-none border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>
      )}

      <Card className="bg-slate-50">
        <CardTitle className="text-sm text-slate-600">Government staff demo access</CardTitle>
        <CardSubtle>Synthetic officer identities for demonstrating the accountability workflow.</CardSubtle>
        <div className="mt-3 space-y-2">
          {OFFICER_PERSONAS.map((p) => (
            <button
              key={p.persona}
              onClick={() => handleDemo(p.persona)}
              disabled={busy !== null}
              className="w-full rounded-none border border-slate-300 bg-white px-3 py-2 text-left text-sm hover:bg-slate-50 disabled:opacity-50"
            >
              <div className="font-medium text-slate-800">{p.label}</div>
              <div className="text-xs text-slate-500">{p.note}</div>
            </button>
          ))}
        </div>
      </Card>
    </div>
  );
}
