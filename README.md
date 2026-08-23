# GrievanceLens (CPGRAMS Enhanced)

**A citizen-first grievance accountability platform.** Not just a complaint tracker — a system that
identifies who is responsible, enforces a deadline, blocks unjustified inter-department transfers,
verifies that submitted evidence actually proves resolution, and lets the citizen dispute an incorrect
closure without filing a new complaint.

> We don't just track whether a grievance is closed — we verify who was responsible, whether they
> acted on time, and whether their evidence actually proves the problem was solved.

Built for the **Build What Moves India** hackathon. See `PROMPT.md`, `PROJECT_CONTEXT.md`, and
`HACKATHON_OBJECTIVE_CITIZEN_FIRST.md` for the full product specification this implements, and
`docs/IGOD_DATA_INVESTIGATION.md` for how the government-organisation data was sourced.

---

## Architecture

```
backend/   FastAPI + SQLAlchemy + SQLite, LangGraph intake workflow, JWT+session auth
frontend/  Next.js (App Router) + TypeScript + Tailwind CSS
```

- **Two-layer government data model**: an Organisation Registry (who exists — real IGOD-sourced
  Union ministries + modeled civic bodies for a fictional demo town) separate from a Responsibility
  Registry (who owns which grievance category), per `CPGRAMS_AI_Government_Organisation_Data_Model.md`.
- **AI recommends, rules enforce**: classification and evidence verification use an LLM when
  `OPENAI_API_KEY` is configured, and fall back to deterministic, registry-grounded heuristics when it
  isn't — the app is fully demoable with zero API keys. Severity, SLA, transfer approval, and closure
  eligibility are always deterministic application code, never LLM output.
- **LangGraph** drives the intake pipeline (classify → resolve responsibility → severity → SLA →
  assign) as a small, auditable graph — see `backend/app/ai/langgraph_workflow.py`.
- Every state-changing action writes an `audit_events` row — the citizen-facing timeline and the
  officer investigation screen both render directly from that table.

## Quick start

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/Scripts/activate      # Windows Git Bash; use venv\Scripts\activate.bat on cmd.exe
pip install -r requirements.txt
cp .env.example .env              # optional — the app runs fine with defaults
uvicorn app.main:app --reload --port 8000
```

The database (`cpgrams.db`, SQLite) is created and **seeded automatically on first startup** —
government registry, synthetic officers/teams, and a batch of historical background complaints that
make the severity-clustering demo work immediately. Delete `cpgrams.db` and restart for a fresh seed.

### 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env.local        # NEXT_PUBLIC_API_BASE_URL, defaults to http://localhost:8000
npm run dev
```

Open **http://localhost:3000**.

## Demo credentials

No real SMS/identity provider is used — this is a hackathon PoC with clearly-labelled synthetic
accounts (`is_demo: true` / `source: synthetic_demo_data` throughout).

| Persona | How to sign in |
|---|---|
| Citizen | `/login` → "Continue with Demo Citizen Account", or mobile `+91 90000 00001` + OTP `123456` (shown on screen — no SMS is sent) |
| Grievance Officer | `/login` → "Grievance Officer" (Arjun Mehta, Executive Engineer (Roads), Rajanagar Municipal Corporation) |
| Supervisor | `/login` → "Supervisor" (Lakshmi Iyer, Superintending Engineer, Roads Division) |
| Verification Agent | `/login` → "Verification Agent" (Kabir Sheikh, Grievance Cell) |

## The 2-minute demo path

1. Sign in as **Citizen** → submit: *"The road outside our school on Lakeview Road has been dug up
   for telecom cable work and has not been restored for weeks. Several residents have complained. The
   municipality and telecom provider keep passing responsibility between each other."* — set locality
   to `Lakeview Road, Ward 7, Rajanagar` (matches the seeded background complaints so severity escalates
   realistically).
2. Watch AI classification → responsibility (Municipal Corporation primary / Telecom Infra supporting)
   → severity (~85/100, driven by real seeded repeat-complaint data) → SLA (48h) → officer assignment,
   all appear with plain-language reasons.
3. Sign in as **Grievance Officer**, open the case → attempt a transfer to the telecom licensee without
   supporting evidence → **blocked**, with the exact registry condition that wasn't met.
4. Upload a generic "Action Initiated" PDF as evidence → **rejected** by the AI Resolution Verifier.
5. Upload a PDF with a location-specific restoration description → **verified**, case auto-resolves.
6. Sign back in as **Citizen** → see the full transparency timeline → click **"I disagree — this is
   not resolved"** → watch the two-reviewer HITL simulation decide (approve / reopen / escalate).

## Environment variables

See `backend/.env.example` and `frontend/.env.example`. Nothing is required to run the demo —
`OPENAI_API_KEY` is optional (enables LLM-based classification/evidence reasoning; heuristic fallback
is used otherwise) and `JWT_SECRET` should be replaced before any real deployment.

## Deployment

This is a two-day hackathon PoC — deployment is intentionally boring:

- **Backend**: any host that runs a long-lived Python process (Render, Railway, Fly.io). Point
  `DATABASE_URL` at a writable path (SQLite file is fine for the demo scale) and set `FRONTEND_ORIGIN`
  to the deployed frontend URL for CORS. Set `COOKIE_SECURE=true` once served over HTTPS.
- **Frontend**: Vercel. Set `NEXT_PUBLIC_API_BASE_URL` to the deployed backend URL.
- No Redis/Kafka/Celery/Kubernetes/vector DB — deliberately out of scope per `PROJECT_CONTEXT.md` §33.

## Known limitations (intentional, hackathon-scoped)

- Heuristic AI fallback is keyword/overlap-based, not a real NLU model — it's honest and
  registry-grounded, but less nuanced than the LLM path.
- No real SMS/OTP gateway, no real government identity integration.
- Sensitive Mode is a UX demonstration (badge + no citizen-identity fields ever sent to the officer
  view) rather than a cryptographic privacy infrastructure.
- Multilingual support is a language tag + browser-native (Web Speech API) voice input; there is no
  server-side translation layer.
- A handful of lower-priority grievance categories (encroachment, stray animals, park maintenance,
  etc.) don't have a dedicated field team seeded, so they route to the general municipal officer pool
  rather than a specialised team.
