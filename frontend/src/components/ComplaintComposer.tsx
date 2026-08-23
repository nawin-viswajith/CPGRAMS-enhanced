"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { api, ApiError } from "@/lib/api";
import type { OrganizationBrief } from "@/lib/types";
import { Button } from "@/components/ui/Button";

const DRAFT_KEY = "grievancelens_complaint_draft";

const LANGUAGES = [
  { code: "en", label: "English", speech: "en-IN" },
  { code: "hi", label: "हिन्दी (Hindi)", speech: "hi-IN" },
  { code: "ta", label: "தமிழ் (Tamil)", speech: "ta-IN" },
  { code: "te", label: "తెలుగు (Telugu)", speech: "te-IN" },
];

interface Draft {
  citizen_text: string;
  language: string;
  locality: string;
  district: string;
  sensitive_mode: boolean;
  ministry_hint: string;
  declaration: boolean;
}

const EMPTY_DRAFT: Draft = {
  citizen_text: "",
  language: "en",
  locality: "",
  district: "Rajanagar District",
  sensitive_mode: false,
  ministry_hint: "",
  declaration: false,
};

export function ComplaintComposer() {
  const { me } = useAuth();
  const router = useRouter();
  const [draft, setDraft] = useState<Draft>(EMPTY_DRAFT);
  const [restored, setRestored] = useState(false);
  const [listening, setListening] = useState(false);
  const [voiceSupported, setVoiceSupported] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [organizations, setOrganizations] = useState<OrganizationBrief[]>([]);
  const [levels, setLevels] = useState<number[]>(Array(16).fill(3));
  // The Web Speech API is a non-standard, browser-vendor-specific API (no
  // official TS DOM types) — treated as `any` deliberately.
  const recognitionRef = useRef<any>(null); // eslint-disable-line @typescript-eslint/no-explicit-any
  const audioCtxRef = useRef<AudioContext | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const micStreamRef = useRef<MediaStream | null>(null);
  const rafRef = useRef<number | null>(null);

  useEffect(() => {
    api.listOrganizations().then(setOrganizations).catch(() => setOrganizations([]));
  }, []);

  useEffect(() => {
    const saved = sessionStorage.getItem(DRAFT_KEY);
    if (saved) {
      const parsed = JSON.parse(saved) as Draft;
      setDraft(parsed);
      // Only announce "restored" when there's something meaningful to
      // restore — otherwise a draft that only ever had a language/checkbox
      // toggle (still valid JSON, still "truthy") shows a confusing banner
      // over an empty form.
      setRestored(parsed.citizen_text.trim().length > 0);
    }
    const w = window as any; // eslint-disable-line @typescript-eslint/no-explicit-any
    setVoiceSupported(Boolean(w.SpeechRecognition || w.webkitSpeechRecognition));
  }, []);

  // Persisted only as a direct result of user edits (never from a mount
  // effect) — an effect keyed on `draft` would fire on mount with the
  // still-default state and clobber a just-restored draft before the
  // restore effect's setDraft above had a chance to apply.
  const update = (patch: Partial<Draft>) =>
    setDraft((d) => {
      const next = { ...d, ...patch };
      sessionStorage.setItem(DRAFT_KEY, JSON.stringify(next));
      return next;
    });

  // Live microphone-amplitude waveform, shown alongside the "Listening…"
  // indicator — SpeechRecognition itself exposes no amplitude data, so this
  // taps the mic separately via Web Audio purely for the visual.
  const BAR_COUNT = 16;

  const stopWaveform = () => {
    if (rafRef.current !== null) cancelAnimationFrame(rafRef.current);
    rafRef.current = null;
    micStreamRef.current?.getTracks().forEach((t) => t.stop());
    micStreamRef.current = null;
    if (audioCtxRef.current) {
      audioCtxRef.current.close().catch(() => {});
      audioCtxRef.current = null;
    }
    analyserRef.current = null;
    setLevels(Array(BAR_COUNT).fill(3));
  };

  const startWaveform = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      micStreamRef.current = stream;
      const AudioCtx = window.AudioContext || (window as any).webkitAudioContext; // eslint-disable-line @typescript-eslint/no-explicit-any
      const ctx: AudioContext = new AudioCtx();
      audioCtxRef.current = ctx;
      const source = ctx.createMediaStreamSource(stream);
      const analyser = ctx.createAnalyser();
      analyser.fftSize = 64;
      source.connect(analyser);
      analyserRef.current = analyser;

      const data = new Uint8Array(analyser.frequencyBinCount);
      const tick = () => {
        analyser.getByteFrequencyData(data);
        const chunk = Math.max(1, Math.floor(data.length / BAR_COUNT));
        const next = Array.from({ length: BAR_COUNT }, (_, i) => {
          const slice = data.subarray(i * chunk, (i + 1) * chunk);
          const avg = slice.reduce((a, b) => a + b, 0) / (slice.length || 1);
          return Math.max(3, Math.min(28, Math.round((avg / 255) * 28)));
        });
        setLevels(next);
        rafRef.current = requestAnimationFrame(tick);
      };
      tick();
    } catch {
      // Mic permission denied/unavailable for the visual tap — speech
      // recognition itself is unaffected, so just skip the waveform.
    }
  };

  const toggleVoice = () => {
    const w = window as any; // eslint-disable-line @typescript-eslint/no-explicit-any
    const Ctor = w.SpeechRecognition || w.webkitSpeechRecognition;
    if (!Ctor) return;

    if (listening) {
      recognitionRef.current?.stop();
      setListening(false);
      stopWaveform();
      return;
    }

    const recognition = new Ctor();
    recognition.lang = LANGUAGES.find((l) => l.code === draft.language)?.speech || "en-IN";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      update({ citizen_text: (draft.citizen_text ? draft.citizen_text + " " : "") + transcript });
    };
    recognition.onend = () => { setListening(false); stopWaveform(); };
    recognition.onerror = () => { setListening(false); stopWaveform(); };
    recognitionRef.current = recognition;
    recognition.start();
    setListening(true);
    startWaveform();
  };

  useEffect(() => stopWaveform, []); // eslint-disable-line react-hooks/exhaustive-deps

  const handleSubmit = async () => {
    setError(null);
    if (draft.citizen_text.trim().length < 10) {
      setError("Please describe your complaint in a bit more detail (at least a sentence or two).");
      return;
    }
    if (!draft.declaration) {
      setError("Please confirm the declaration below before submitting.");
      return;
    }
    if (!me) {
      sessionStorage.setItem("post_login_redirect", window.location.pathname);
      router.push("/login");
      return;
    }
    setSubmitting(true);
    try {
      const grievance = await api.createGrievance({
        citizen_text: draft.citizen_text,
        original_language: draft.language,
        input_mode: "text",
        state: "Tamil Nadu",
        district: draft.district || undefined,
        locality: draft.locality || undefined,
        sensitive_mode: draft.sensitive_mode,
      });
      sessionStorage.removeItem(DRAFT_KEY);
      router.push(`/complaint/${grievance.id}`);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Something went wrong submitting your complaint. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="rounded-none border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
      <h1 className="text-2xl font-semibold text-slate-900">How can we help you today?</h1>
      <p className="mt-1 text-sm text-slate-500">
        Describe your problem in your own words. We&apos;ll figure out who is responsible, by when they must
        act, and show you proof once it&apos;s actually fixed.
      </p>

      {restored && (
        <p className="mt-4 rounded-none bg-green-50 px-3 py-2 text-sm text-green-700">
          ✓ Welcome back. Your complaint draft has been restored.
        </p>
      )}

      <div className="mt-5">
        <textarea
          value={draft.citizen_text}
          onChange={(e) => update({ citizen_text: e.target.value })}
          placeholder="e.g. The road outside our school has been dug up for telecom cable work and hasn't been restored for weeks…"
          rows={5}
          className="w-full resize-none rounded-none border border-slate-300 px-4 py-3 text-sm leading-relaxed placeholder:text-slate-400 focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
        />
      </div>

      <div className="mt-3 flex flex-wrap items-center gap-3">
        <button
          onClick={toggleVoice}
          disabled={!voiceSupported}
          title={voiceSupported ? "Speak your complaint" : "Voice input isn't supported in this browser"}
          className={`inline-flex items-center gap-2 rounded-none border px-4 py-2 text-sm font-medium transition-colors ${
            listening
              ? "border-red-300 bg-red-50 text-red-700"
              : "border-slate-300 bg-white text-slate-700 hover:bg-slate-50"
          } disabled:cursor-not-allowed disabled:opacity-40`}
        >
          🎙 {listening ? "Listening… tap to stop" : "Speak your complaint"}
        </button>

        {listening && (
          <div className="flex h-8 items-end gap-0.5 border border-red-200 bg-red-50 px-2 py-1" aria-hidden>
            {levels.map((h, i) => (
              <span
                key={i}
                className="w-1 flex-none bg-red-500 transition-[height] duration-75"
                style={{ height: `${h}px` }}
              />
            ))}
          </div>
        )}

        <select
          value={draft.language}
          onChange={(e) => update({ language: e.target.value })}
          className="rounded-none border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700"
        >
          {LANGUAGES.map((l) => (
            <option key={l.code} value={l.code}>🌐 {l.label}</option>
          ))}
        </select>
      </div>

      <div className="mt-5 grid gap-3 sm:grid-cols-2">
        <div>
          <label className="mb-1 block text-xs font-medium text-slate-500">Locality / area</label>
          <input
            value={draft.locality}
            onChange={(e) => update({ locality: e.target.value })}
            placeholder="e.g. Lakeview Road, Ward 7, Rajanagar"
            className="w-full rounded-none border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs font-medium text-slate-500">District</label>
          <input
            value={draft.district}
            onChange={(e) => update({ district: e.target.value })}
            className="w-full rounded-none border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
          />
        </div>
      </div>

      <div className="mt-5">
        <label className="mb-1 block text-xs font-medium text-slate-500">
          Ministry / Department (optional)
        </label>
        <input
          list="ministry-department-options"
          value={draft.ministry_hint}
          onChange={(e) => update({ ministry_hint: e.target.value })}
          placeholder="Start typing to search, or leave blank — our AI identifies the responsible authority either way"
          className="w-full rounded-none border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
        />
        <datalist id="ministry-department-options">
          {organizations.map((o) => (
            <option key={o.id} value={o.name} />
          ))}
        </datalist>
        <p className="mt-1 text-xs text-slate-400">
          Unlike a traditional grievance portal, you don&apos;t need to know this — it&apos;s here only if you
          already do.
        </p>
      </div>

      <label className="mt-4 flex items-start gap-2 text-sm text-slate-600">
        <input
          type="checkbox"
          checked={draft.sensitive_mode}
          onChange={(e) => update({ sensitive_mode: e.target.checked })}
          className="mt-0.5 h-4 w-4 rounded border-slate-300 text-indigo-700 focus:ring-indigo-500"
        />
        <span>
          <span className="font-medium text-slate-800">Protect my identity from the responding agency</span>
          <br />
          The responding department will see the problem and location needed to act, but not your personal
          contact details.
        </span>
      </label>

      <label className="mt-3 flex items-start gap-2 text-sm text-slate-600">
        <input
          type="checkbox"
          checked={draft.declaration}
          onChange={(e) => update({ declaration: e.target.checked })}
          className="mt-0.5 h-4 w-4 rounded border-slate-300 text-indigo-700 focus:ring-indigo-500"
        />
        <span>
          I hereby declare that the information given above is true to the best of my knowledge and belief.
        </span>
      </label>

      {error && (
        <p className="mt-4 rounded-none border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>
      )}

      <div className="mt-6 flex items-center justify-between">
        <Button size="lg" onClick={handleSubmit} loading={submitting}>
          Submit Grievance
        </Button>
      </div>
    </div>
  );
}
