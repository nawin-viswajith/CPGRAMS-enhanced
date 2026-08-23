"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useAuth } from "@/lib/auth-context";
import { api, ApiError } from "@/lib/api";
import { Button } from "@/components/ui/Button";

const OFFICER_ROLES = new Set(["GRIEVANCE_OFFICER", "SUPERVISOR", "VERIFICATION_AGENT", "OFFICER"]);

interface Message {
  role: "assistant" | "citizen";
  text: string;
}

const GREETING: Message = {
  role: "assistant",
  text: "Hi! What's the problem — go ahead and describe it however's easiest.",
};

export function ChatWidget() {
  const { me } = useAuth();
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([GREETING]);
  const [input, setInput] = useState("");
  const [thinking, setThinking] = useState(false);
  const [readyToSubmit, setReadyToSubmit] = useState(false);
  const [locality, setLocality] = useState("");
  const [submitted, setSubmitted] = useState<{ code: string; id: string } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, thinking]);

  if (me?.user.role && OFFICER_ROLES.has(me.user.role)) return null;

  const handleSend = async () => {
    const text = input.trim();
    if (!text) return;
    const nextMessages: Message[] = [...messages, { role: "citizen", text }];
    setMessages(nextMessages);
    setInput("");
    setThinking(true);
    setError(null);
    try {
      const fullText = nextMessages.filter((m) => m.role === "citizen").map((m) => m.text).join(". ");
      const result = await api.chatAssist(fullText);
      setMessages((prev) => [...prev, { role: "assistant", text: result.reply }]);
      setReadyToSubmit(result.ready_to_submit);
    } catch {
      setMessages((prev) => [
        ...prev, { role: "assistant", text: "Sorry, I had trouble processing that. Could you try rephrasing?" },
      ]);
    } finally {
      setThinking(false);
    }
  };

  const handleSubmitGrievance = async () => {
    setError(null);
    const citizenText = messages.filter((m) => m.role === "citizen").map((m) => m.text).join(". ");
    if (citizenText.trim().length < 10) {
      setError("Tell me a little more before I submit this as a grievance.");
      return;
    }
    setThinking(true);
    try {
      const grievance = await api.createGrievance({
        citizen_text: citizenText, original_language: "en", input_mode: "text",
        state: "Tamil Nadu", locality: locality || undefined, sensitive_mode: false,
      });
      setSubmitted({ code: grievance.code, id: grievance.id });
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Something went wrong submitting this. Please try the Lodge Grievance form instead.");
    } finally {
      setThinking(false);
    }
  };

  return (
    <div className="fixed bottom-5 right-5 z-50">
      {open && (
        <div className="mb-3 flex h-[30rem] w-80 flex-col overflow-hidden rounded-none border border-slate-200 bg-white shadow-xl sm:w-96">
          <div className="flex items-center justify-between bg-indigo-700 px-4 py-3 text-white">
            <span className="font-medium">Grievance Assistant</span>
            <button onClick={() => setOpen(false)} aria-label="Close chat" className="text-indigo-100 hover:text-white">
              ✕
            </button>
          </div>

          {!me ? (
            <div className="flex flex-1 flex-col items-center justify-center gap-3 p-6 text-center text-sm text-slate-500">
              <p>Sign in to use the grievance assistant — it submits directly to your account.</p>
              <Link href="/login" className="rounded-none bg-indigo-700 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-800">
                Sign In
              </Link>
            </div>
          ) : submitted ? (
            <div className="flex flex-1 flex-col items-center justify-center gap-3 p-6 text-center text-sm">
              <p className="text-2xl">✓</p>
              <p className="text-slate-700">
                Registered as <strong>{submitted.code}</strong>.
              </p>
              <Link
                href={`/complaint/${submitted.id}`}
                className="rounded-none bg-indigo-700 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-800"
              >
                View case details
              </Link>
              <button
                onClick={() => {
                  setSubmitted(null); setMessages([GREETING]); setReadyToSubmit(false); setLocality("");
                }}
                className="text-xs text-slate-400 underline"
              >
                Start a new conversation
              </button>
            </div>
          ) : (
            <>
              <div ref={scrollRef} className="flex-1 space-y-3 overflow-y-auto p-4">
                {messages.map((m, i) => (
                  <div key={i} className={`flex ${m.role === "citizen" ? "justify-end" : "justify-start"}`}>
                    <div
                      className={`max-w-[85%] whitespace-pre-wrap break-words px-3 py-2 text-sm leading-relaxed ${
                        m.role === "citizen"
                          ? "rounded-lg rounded-br-none bg-indigo-700 text-white"
                          : "rounded-lg rounded-bl-none bg-slate-100 text-slate-700"
                      }`}
                    >
                      {m.text}
                    </div>
                  </div>
                ))}
                {thinking && <div className="text-xs text-slate-400">Thinking…</div>}
              </div>

              {readyToSubmit && (
                <div className="border-t border-slate-100 px-4 py-2">
                  <input
                    value={locality}
                    onChange={(e) => setLocality(e.target.value)}
                    placeholder="Where did this happen? (locality/area)"
                    className="w-full rounded-none border border-slate-300 px-2.5 py-1.5 text-xs focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                  />
                  <Button size="sm" className="mt-2 w-full" onClick={handleSubmitGrievance} loading={thinking}>
                    Submit as Grievance
                  </Button>
                </div>
              )}
              {error && <p className="px-4 py-1 text-xs text-red-600">{error}</p>}

              <div className="flex items-center gap-2 border-t border-slate-200 p-3">
                <input
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && handleSend()}
                  placeholder="Type your message…"
                  className="flex-1 rounded-none border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                />
                <button
                  onClick={handleSend}
                  disabled={thinking || !input.trim()}
                  className="flex h-9 w-9 flex-none items-center justify-center rounded-none bg-indigo-700 text-white disabled:opacity-40"
                  aria-label="Send"
                >
                  ➤
                </button>
              </div>
            </>
          )}
        </div>
      )}

      <button
        onClick={() => setOpen((o) => !o)}
        className="flex h-14 w-14 items-center justify-center rounded-none bg-indigo-700 text-2xl text-white shadow-lg hover:bg-indigo-800"
        aria-label="Open grievance assistant chat"
      >
        {open ? "✕" : "💬"}
      </button>
    </div>
  );
}
