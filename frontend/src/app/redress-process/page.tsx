import { Card, CardSubtle, CardTitle } from "@/components/ui/Card";

const STEPS = [
  { title: "Complaint registered", desc: "Your complaint is logged and given a reference number immediately." },
  { title: "AI understands your complaint", desc: "Natural-language classification identifies the category — no need to know government terminology." },
  { title: "Responsibility identified", desc: "A structured responsibility registry (not guesswork) determines the primary owner and any supporting agencies, with jurisdiction checked." },
  { title: "Severity & deadline set", desc: "Repeated complaints from the same area raise priority. A deterministic engine — never an AI guess — sets the response deadline." },
  { title: "Officer & supervisor assigned", desc: "A specific accountable person is named, not just a department." },
  { title: "Transfer requests are gated", desc: "If the assigned department tries to pass the case elsewhere, a checklist and the responsibility registry must actually support it — unsupported transfers are blocked outright." },
  { title: "Evidence is verified, not assumed", desc: "When the department claims resolution, an AI Resolution Verifier checks the actual evidence against your original complaint. Generic or irrelevant documents are rejected." },
  { title: "You confirm or dispute", desc: "You decide whether your problem is actually solved. Disputing keeps the case open for independent review — you never have to start over." },
];

export default function RedressProcessPage() {
  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <nav className="mb-2 text-xs text-slate-400">Home / Redress Process</nav>
        <h1 className="text-xl font-semibold text-slate-900">How the redress process works</h1>
        <p className="mt-1 text-sm text-slate-500">
          A traditional grievance system tracks status. This one tracks accountability — from who is
          responsible through to verified proof of resolution.
        </p>
      </div>

      <Card>
        <div className="space-y-0">
          {STEPS.map((step, i) => (
            <div key={step.title} className="relative flex gap-3 pb-6 last:pb-0">
              {i !== STEPS.length - 1 && (
                <span className="absolute left-[15px] top-8 h-full w-px bg-slate-200" aria-hidden />
              )}
              <span className="z-10 flex h-8 w-8 flex-none items-center justify-center rounded-none bg-indigo-100 text-sm font-semibold text-indigo-700">
                {i + 1}
              </span>
              <div>
                <div className="font-medium text-slate-900">{step.title}</div>
                <p className="mt-0.5 text-sm text-slate-500">{step.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </Card>

      <Card className="bg-slate-50">
        <CardTitle className="text-sm">The principle behind it</CardTitle>
        <CardSubtle>
          AI recommends. Deterministic rules enforce severity, deadlines, and closure eligibility. Humans
          resolve disputes through independent review. Every step is logged to an audit trail you can see
          in full on your case page.
        </CardSubtle>
      </Card>
    </div>
  );
}
