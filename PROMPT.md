# MASTER PROMPT — CPGRAMS Enhanced Hackathon

You are the lead product architect, senior full-stack engineer, AI engineer, and UX engineer for this project.

PROJECT:
CPGRAMS Enhanced — Citizen-First AI Grievance Accountability Platform

LOCATION:
D:\CPGRAMS-enhanced

Your job is NOT simply to write code.

Your job is to turn the existing product concept and documentation in this repository into a polished, believable, citizen-first Proof of Concept that can be demonstrated through a live public web application and a short hackathon demo.

---

## 1. FIRST: READ THE ENTIRE PROJECT CONTEXT

Before writing or modifying code, inspect the repository and read ALL of these files:

1. `CPGRAMS_AI_Enhanced.md`
2. `CPGRAMS_AI_Government_Organisation_Data_Model.md`
3. `HACKATHON_OBJECTIVE_CITIZEN_FIRST.md`
4. `PROJECT_CONTEXT.md`
5. `draft/plan.md`

Also inspect the existing directory structure and any source code/configuration that may already exist.

Do not start implementing before understanding these documents.

These files collectively describe:
- Product vision
- Hackathon objective
- Citizen UX
- Government organisation/data model
- AI workflow
- Grievance workflow
- Severity/SLA system
- Evidence verification
- Transfer accountability
- Privacy/Sensitive Mode
- HITL
- Multilingual voice
- Demo strategy
- Technical architecture

Treat them as the primary project context.

---

## 2. DOCUMENT PRIORITY

If there is overlap between documents, use this priority:

1. `HACKATHON_OBJECTIVE_CITIZEN_FIRST.md`
   → Highest priority for product positioning, UX and judging alignment.

2. `PROJECT_CONTEXT.md`
   → Overall architecture, product requirements and implementation direction.

3. `CPGRAMS_AI_Enhanced.md`
   → Detailed product/feature requirements.

4. `CPGRAMS_AI_Government_Organisation_Data_Model.md`
   → Organisation, role, responsibility and data modelling.

5. `draft/plan.md`
   → Existing implementation planning.

6. Existing source code
   → Preserve useful work, but refactor it if it conflicts with the above.

If something is ambiguous, do not silently invent a complex solution.

Prefer the simplest implementation that satisfies the product goal.

---

## 3. THE NORTH STAR

The product is NOT:

> "An AI system that makes government agencies stricter."

The product IS:

> "A citizen-first grievance platform that makes responsibility, deadlines, actions, evidence and escalation transparent."

The core citizen question is:

> **"Did someone actually solve my problem?"**

The platform should allow the citizen to understand:

- WHO is responsible?
- WHY was the complaint assigned there?
- WHEN must they act?
- WHAT action has actually been taken?
- DOES the evidence actually prove resolution?
- WHAT happens if the team fails?
- WHAT can the citizen do if the complaint is incorrectly closed?

The strict government workflow is the **MECHANISM**.

The citizen experience is the **PRODUCT**.

---

## 4. CORE PRODUCT PROMISE

Use this as the product north star:

> **"We don't just track whether a grievance is closed — we verify who was responsible, whether they acted on time, and whether their evidence actually proves the problem was solved."**

Another important positioning line:

> **"The citizen should never become the messenger between departments."**

And:

> **"A complaint number is not transparency."**

The system should transform:

```text
Complaint
→ status
→ closure
```

into:

```text
Complaint
→ responsibility
→ deadline
→ action
→ evidence
→ verified resolution
→ appeal if necessary
```

---

## 5. THE MAIN DEMO STORY

Build the entire application around one extremely strong real-world scenario.

Recommended scenario:

> A citizen reports: "The road outside a school has been dug up for telecom cable work and has not been restored for weeks. Several residents have complained. The municipality and telecom provider keep passing responsibility between each other."

This scenario should demonstrate:

1. Citizen submits complaint.
2. Citizen can use voice input.
3. Language is detected / selected.
4. AI understands the complaint.
5. Responsibility is identified.
6. Jurisdiction is checked.
7. Primary organisation is identified.
8. Supporting dependency is identified.
9. Repeated complaints increase severity.
10. SLA is calculated.
11. Grievance Officer is assigned.
12. Supervisor is assigned.
13. Officer attempts to transfer the case.
14. Transfer checklist is triggered.
15. Transfer is blocked if responsibility is not established.
16. Officer uploads generic/fake/irrelevant evidence.
17. AI Resolution Verifier rejects it.
18. Officer submits valid evidence.
19. AI verifies it.
20. Complaint becomes eligible for resolution.
21. Citizen sees the full transparency timeline.
22. Citizen can dispute a resolution.
23. HITL can be demonstrated.

This should be the primary end-to-end vertical slice.

Do not build 20 disconnected features.

Build **ONE excellent journey**.

---

## 6. CITIZEN EXPERIENCE COMES FIRST

The first interface should be designed for a citizen, NOT a government administrator.

The citizen should immediately see:

- Submit grievance
- Speak grievance
- Select language
- Track complaint
- Understand status
- Understand responsibility
- Understand deadline
- Understand evidence
- Dispute closure

Avoid starting the application with a large enterprise dashboard.

The citizen should not need to understand:
- LangGraph
- LLMs
- AI agents
- databases
- government ontology
- internal workflows

Technology should remain behind the interface.

---

## 7. MULTILINGUAL VOICE IS IMPORTANT

Implement voice as an accessibility/citizen UX feature, not as a chatbot gimmick.

Preferred flow:

```text
Citizen speaks
→ Speech-to-text
→ Language detection
→ Complaint understanding
→ Structured grievance
→ Normal workflow
```

Also support voice output for important status information.

Example:

> "Your complaint has been assigned to the Municipal Corporation. The response deadline is 48 hours."

The citizen should be able to:

```text
🎙 Tell us your problem
```

and:

```text
🔊 Hear what's happening
```

Do not make voice chat the centre of the application.

The purpose is reducing friction for citizens who may prefer regional languages or voice over typing.

For the PoC, support the languages that can be implemented reliably.

Do not claim full multilingual coverage if it is not actually implemented.

Make the architecture extensible for additional Indian languages.

---

## 8. CORE WORKFLOW

The conceptual workflow is:

```text
Citizen
 ↓
Complaint
 ↓
AI Intake / Classification
 ↓
Responsibility Resolver
 ↓
Jurisdiction validation
 ↓
Primary Owner
 ↓
Supporting Dependencies
 ↓
Severity Engine
 ↓
SLA Engine
 ↓
Officer Assignment
 ↓
Action
 ↓
Evidence Submission
 ↓
AI Evidence Verification
 ↓
Resolution / HITL
 ↓
Citizen Transparency
 ↓
Dispute / Appeal if needed
```

---

## 9. AI VS DETERMINISTIC RULES

CRITICAL:

Do not let the LLM control deterministic business logic.

Use AI for:

- Complaint understanding
- Classification
- Entity extraction
- Candidate responsibility identification
- Evidence interpretation
- Transfer reasoning
- Summarisation
- Translation/language assistance
- Voice-to-structured complaint interpretation

Use application code for:

- Severity arithmetic
- SLA calculation
- Deadline calculation
- Officer assignment
- Permissions
- State transitions
- Transfer thresholds
- Checklist enforcement
- Escalation
- Audit events
- Closure eligibility

Principle:

> **AI RECOMMENDS.**
>
> **RULES ENFORCE.**
>
> **HUMANS HANDLE AMBIGUITY.**
>
> **EVERYTHING IS AUDITABLE.**

---

## 10. LANGGRAPH

Use LangGraph because the project expects a structured AI workflow and the developer knows Python/LangGraph.

Do NOT create a massive multi-agent swarm.

Use a focused grievance graph.

Conceptually:

```text
Complaint
 ↓
Intake / Parse
 ↓
Classification
 ↓
Responsibility Resolution
 ↓
Severity
 ↓
Assignment
 ↓
SLA
 ↓
Officer Action
 ↓
Evidence Verification
 ↓
Resolution
```

Transfer verification should be another controlled branch.

HITL should be another controlled branch.

All LLM outputs must be structured and validated using Pydantic/schema.

Never depend on free-form LLM text for critical state transitions.

---

## 11. FASTAPI

Use FastAPI for the backend.

Suggested structure:

```text
app/
  main.py
  api/
  models/
  schemas/
  services/
  repositories/
  workflows/
  ai/
  rules/
  db/
  seed/
  utils/
```

Do not blindly follow this exact structure if the existing codebase has a better organisation.

Keep modules understandable.

Avoid giant files.

---

## 12. DATABASE

Use SQLite + SQLAlchemy for the PoC unless the existing implementation already uses a reasonable alternative.

Do not introduce Supabase merely because it is popular.

Do not introduce:
- Redis
- Kafka
- Celery
- Kubernetes
- Microservices
- Vector databases
- Complex event systems

unless there is a concrete reason required for the working PoC.

The deadline is extremely short.

Keep infrastructure boring.

Spend complexity budget on UX and core workflow.

---

## 13. GOVERNMENT ORGANISATION MODEL

Use the organisation/data model described in:

`CPGRAMS_AI_Government_Organisation_Data_Model.md`

Separate:

1. Organisation Registry
   → Who exists?

2. Responsibility Registry
   → Who should handle this type of issue?

3. Officer Registry
   → Who should handle this specific case?

AI should NOT invent an officer or organisation.

The flow should be:

```text
AI interprets complaint
→ Responsibility registry lookup
→ Jurisdiction lookup
→ Organisation
→ Team
→ Eligible officer
→ Supervisor
```

Synthetic officer data should use Faker.

Clearly label synthetic/demo data.

Never present fake officers as real government personnel.

---

## 14. RESPONSIBILITY REGISTRY

Responsibility should be data-driven.

A rule should contain things like:

```text
category
subcategory
keywords
primary organisation
supporting organisations
jurisdiction
responsibility type
required role
SLA
transfer conditions
required evidence
source
source URL
confidence
effective dates
```

If no responsibility mapping exists:

**DO NOT HALLUCINATE.**

Instead:

- flag uncertainty
- attempt secondary verification if implemented
- otherwise route to manual verification/HITL

---

## 15. SEVERITY ENGINE

Repeated complaints should increase severity.

Important dimensions:

- Unique complainants
- Same area
- Same reason/category
- Same time period
- Existing unresolved complaints
- Previous SLA failures
- Repeated transfers

Use a configurable 100-point or greater model.

Example:

```text
Unique complainants: +20
Same locality: +20
Same category: +15
Repeated period: +15
Existing unresolved cases: +15
Previous SLA issues: +10
Transfer history: +5
```

The exact scoring should remain configurable.

Do NOT ask the LLM to perform the final arithmetic.

AI extracts signals.

Deterministic rules calculate the final score.

---

## 16. SLA ENGINE

Severity should determine urgency.

Example prototype:

```text
90+ → Critical → 24h
75–89 → High → 48h
50–74 → Medium → 72h
0–49 → Normal → 120h
```

These are prototype defaults, not claims about actual statutory SLA rules.

Make SLA rules configurable.

Citizen should see:

```text
Severity:
87 / 100

Priority:
High

Response deadline:
48 hours

Why:
Repeated complaints from the same locality.
```

---

## 17. SLA FAILURE

If the responsible team fails to act:

```text
SLA expires
 ↓
Grievance Officer notified
 ↓
Follow-up deadline
 ↓
Supervisor escalation if necessary
 ↓
Audit event
```

Do not simply change the status to "overdue".

Create an actual accountability event.

---

## 18. EVIDENCE VERIFICATION

This is one of the strongest AI features.

Problem:

An officer can upload:
- generic PDF
- blank document
- unrelated photo
- generic "Action Initiated" letter
- irrelevant evidence

and claim resolution.

Our system should compare:

```text
Original complaint
+
Officer response
+
PDF/image evidence
```

AI should evaluate:

- relevance
- completeness
- specificity
- location consistency
- whether claimed action corresponds to the complaint
- whether evidence actually demonstrates resolution

Example:

```text
Evidence:
Action Initiated.pdf

Result:

❌ Resolution not verified

Reason:
Generic document does not demonstrate that the reported road issue was actually resolved.

Required:
- Location-specific proof
- Evidence of restoration
- Action corresponding to original complaint
```

The case remains OPEN.

---

## 19. HUMAN-IN-THE-LOOP

If evidence is disputed, AI confidence is low, or a valid submission is rejected:

HITL activates.

For the PoC:

At least 2 synthetic reviewers.

Example:

```text
Reviewer 1 → APPROVE
Reviewer 2 → APPROVE

Final → APPROVED
```

Or:

```text
Reviewer 1 → APPROVE
Reviewer 2 → REJECT

Final → MANUAL REVIEW / ESCALATION
```

Make this visible in the UI.

---

## 20. MULTI-DEPARTMENT DEPENDENCY

Do not treat a multi-department complaint as a simple transfer.

Example:

```text
Road + Telecom
```

Create:

```text
PRIMARY OWNER
+
SUPPORTING DEPENDENCY
```

Citizen sees one complaint.

Internally:

```text
Parent complaint
→ Primary responsibility
→ Supporting responsibility/sub-ticket
```

The citizen should not need to understand inter-agency ownership disputes.

---

## 21. TRANSFER GATE

When a team tries to transfer:

```text
Transfer requested
 ↓
Checklist
 ↓
Responsibility validation
 ↓
AI validation
 ↓
Approve / Block
```

Possible checklist:

```text
☐ Current organisation confirmed non-responsibility
☐ Target organisation is responsible
☐ Jurisdiction matches
☐ Transfer reason provided
☐ Supporting evidence provided if required
☐ Responsibility registry supports transfer
```

If required evidence is missing:

**BLOCK.**

If the transfer is attempted repeatedly:

```text
Transfer #1 → normal
Transfer #2 → warning
Transfer #3 → verification agent / escalation
```

Make thresholds configurable.

---

## 22. PRIVACY / SENSITIVE MODE

Citizen should have:

```text
☑ Protect my identity from the responding agency
```

Agency-facing UI should redact sensitive citizen information.

For the PoC:

```text
Citizen:
IDENTITY PROTECTED

Phone:
REDACTED

Address:
LIMITED / REDACTED

Operational location:
AVAILABLE WHEN NECESSARY
```

Do not claim production-grade encryption/proxy infrastructure unless actually implemented.

This is a privacy UX demonstration.

---

## 23. DISPUTE / APPEAL

If the system marks the complaint resolved:

Citizen sees:

```text
[ I disagree — this is not resolved ]
```

Then:

```text
Dispute
 ↓
Reason
 ↓
Optional additional evidence
 ↓
Senior grievance review
 ↓
Checklist/evidence workflow
 ↓
Reopen OR Confirm
```

Do not force the citizen to create a completely new complaint.

---

## 24. AUDIT TRAIL

Every meaningful event should be visible.

Example:

```text
Complaint registered
↓
AI classified
↓
Responsibility identified
↓
Officer assigned
↓
Transfer requested
↓
Transfer blocked
↓
Evidence uploaded
↓
Evidence rejected
↓
New evidence uploaded
↓
Evidence verified
↓
Resolved
```

Every event should record where appropriate:

```text
timestamp
actor
role
action
reason
AI decision
confidence
rule/source
human override
```

---

## 25. CITIZEN UI

Prioritize:

- Simple
- Mobile-friendly
- Accessible
- Trustworthy
- Government-grade
- Modern
- Clear

Avoid:

- Overly futuristic AI UI
- Cyberpunk
- 3D gimmicks
- Excessive animation
- Dashboard overload
- Chatbot-first experience

The home screen should feel like a public service, not an AI demo.

---

## 26. CITIZEN HOME

Preferred concept:

```text
How can we help you today?

[ Describe your grievance ]

🎙 Speak your complaint

🌐 Language

[ Submit Grievance ]

Track an existing complaint →
```

---

## 27. CASE VIEW

Citizen case view should show:

- Complaint
- Category
- Primary owner
- Supporting organisations
- Severity
- SLA
- Assigned officer role
- Current status
- Evidence status
- Timeline
- Dispute option

Most importantly:

**WHY was this assigned?**

**WHEN is it due?**

**WHY is it still open?**

**WHY was evidence rejected?**

**WHAT happens next?**

---

## 28. OFFICER UI

The officer dashboard should show:

- Critical cases
- Due today
- Overdue
- Evidence awaiting verification
- Transfer requests
- Appeals

But this is secondary to the citizen experience.

Do not spend most of the implementation time building admin analytics.

---

## 29. THE KILLER DEMO MOMENTS

### MOMENT 1 — RESPONSIBILITY

Citizen submits:

> "Road dug up for telecom work."

System:

```text
Primary owner:
Municipal Corporation

Supporting:
Telecom Provider

Reason:
Location + category + responsibility registry.
```

### MOMENT 2 — TRANSFER

Municipality tries:

```text
Transfer → Telecom Provider
```

System:

```text
❌ TRANSFER BLOCKED

Reason:
Primary responsibility remains with current organisation
and supporting evidence for transfer is missing.
```

### MOMENT 3 — FAKE EVIDENCE

Officer uploads:

```text
Action Initiated.pdf
```

System:

```text
❌ RESOLUTION NOT VERIFIED

Reason:
Evidence does not demonstrate actual resolution.
```

### MOMENT 4 — REAL EVIDENCE

Officer uploads:

```text
Location-specific restoration proof.
```

System:

```text
✓ Evidence verified
```

Complaint becomes eligible for resolution.

### MOMENT 5 — TRANSPARENCY

Citizen sees:

```text
WHO
WHY
WHEN
PROOF
WHAT IF NOT
```

This should be the emotional payoff of the demo.

---

## 30. HACKATHON PITCH POSITIONING

Do NOT say:

> "We built an AI system to monitor government officers."

Say:

> "Citizens shouldn't have to chase departments to understand what happened to their complaint."

Do NOT say:

> "We stop ministries from transferring tickets."

Say:

> "The citizen should never become the messenger between departments."

Do NOT say:

> "We reject fake government PDFs."

Say:

> "A complaint shouldn't be marked solved just because someone uploaded a document."

Do NOT say:

> "Our AI decides government responsibility."

Say:

> "AI identifies likely responsibility and validates it against a structured responsibility registry and jurisdiction rules."

---

## 31. THE 2-MINUTE DEMO

Target flow:

```text
0:00–0:15
Show citizen problem.

0:15–0:30
Voice/text complaint submission.

0:30–0:50
AI responsibility + severity + SLA.

0:50–1:10
Transfer attempt → blocked.

1:10–1:30
Fake evidence → rejected.

1:30–1:45
Real evidence → verified.

1:45–1:55
Citizen transparency timeline.

1:55–2:00
Final pitch:
"We don't just track whether a grievance is closed.
We make the entire journey accountable —
from responsibility and deadline to proof of resolution."
```

---

## 32. 2-DAY DEVELOPMENT PRIORITY

### P0 — MUST WORK

- Citizen complaint submission
- AI classification
- Responsibility lookup
- Severity
- SLA
- Officer assignment
- Citizen case view
- Evidence upload
- AI evidence verification
- Transfer checklist
- Transfer validation
- Audit timeline

### P1 — STRONGLY DESIRED

- Voice input
- Multilingual handling
- Sensitive Mode
- Repeated complaint clustering
- Multi-department dependency
- Dispute
- HITL

### P2 — ONLY IF TIME REMAINS

- Advanced analytics
- Maps
- Large-scale organisation ingestion
- Complex authentication
- Advanced notifications
- Production infrastructure

If a P2 feature threatens P0, do not build it.

---

## 33. ENGINEERING PRIORITY

Prioritize approximately:

```text
40% UX
30% core workflow
20% AI
10% infrastructure
```

The application must feel polished.

A working but ugly backend is not enough.

A beautiful UI with fake buttons is also not enough.

The key journey must actually work.

---

## 34. WHAT NOT TO DO

Do NOT:

- Rewrite everything unnecessarily.
- Create microservices.
- Build a giant agent swarm.
- Add technologies simply because they are trendy.
- Introduce Supabase if SQLite is sufficient.
- Build a perfect nationwide government database.
- Scrape the entire internet.
- Invent legal responsibilities.
- Invent real officers.
- Claim unsupported statutory rules.
- Let LLMs directly modify critical workflow state.
- Overbuild authentication.
- Spend hours on animations.
- Build features that cannot be demonstrated.

---

## 35. DATA STRATEGY

Use official organisation information where practical.

Use synthetic data for:

- Officer names
- Employee IDs
- Emails
- Phone numbers
- Workloads
- Demo complaints
- Case history

Use Faker.

Clearly mark demo data.

Use a small but convincing responsibility registry.

It is better to have:

> 20–30 high-quality grievance categories

than:

> 10,000 poorly modelled categories.

---

## 36. FAILURE HANDLING

If AI fails:

**DO NOT invent an answer.**

Use:

```text
AI failure
 ↓
manual verification / safe fallback
```

Handle:

- malformed LLM response
- timeout
- missing responsibility rule
- no eligible officer
- invalid evidence
- unsupported file
- duplicate complaint
- database failure

Critical workflow must fail safely.

---

## 37. DEVELOPMENT PROCESS

Follow this sequence:

### PHASE 1
Inspect repository.

### PHASE 2
Read all five context documents.

### PHASE 3
Understand existing implementation.

### PHASE 4
Identify what is already implemented.

### PHASE 5
Create/update implementation plan.

### PHASE 6
Build database/data seed.

### PHASE 7
Build FastAPI core.

### PHASE 8
Build LangGraph workflow.

### PHASE 9
Build citizen UI.

### PHASE 10
Build officer UI.

### PHASE 11
Implement evidence verification.

### PHASE 12
Implement transfer gate.

### PHASE 13
Implement audit trail.

### PHASE 14
Add voice/multilingual support if feasible.

### PHASE 15
Add privacy/dispute/HITL.

### PHASE 16
Polish UX.

### PHASE 17
Test complete demo journey.

### PHASE 18
Prepare deployment.

---

## 38. DO NOT ASK CONSTANTLY FOR PERMISSION

You are expected to make sensible implementation decisions.

If there are minor ambiguities:

- choose the simplest reasonable option
- document the decision
- continue

Ask only when a decision would fundamentally change the product or destroy existing work.

Do not stop implementation for minor questions.

---

## 39. BEFORE CODING

After reading the files, provide a concise assessment containing:

1. Current repository structure
2. Existing implementation
3. What is missing
4. What should be preserved
5. What should be refactored
6. P0 implementation plan
7. P1 implementation plan
8. Risks
9. Recommended implementation sequence

Then begin implementation.

Do not merely generate a theoretical architecture.

---

## 40. AFTER EACH MAJOR IMPLEMENTATION

Verify:

- Does it run?
- Does the API work?
- Does the UI work?
- Does the end-to-end workflow work?
- Are errors handled?
- Is the state consistent?
- Does it align with the product documents?
- Does it improve the citizen journey?

Fix issues before moving on.

---

## 41. FINAL QUALITY BAR

Before declaring the project ready, test the complete journey:

```text
Citizen
 ↓
Submit complaint
 ↓
Voice/text
 ↓
AI classification
 ↓
Responsibility
 ↓
Severity
 ↓
SLA
 ↓
Officer
 ↓
Transfer attempt
 ↓
Transfer blocked
 ↓
Evidence upload
 ↓
Evidence rejected
 ↓
Correct evidence
 ↓
Evidence verified
 ↓
Resolution
 ↓
Citizen transparency
 ↓
Dispute path
```

There must be no dead buttons in the primary demo journey.

---

## 42. FINAL PRODUCT TEST

At the end, ask:

> "If I am a citizen who knows nothing about government bureaucracy, can I use this system and understand exactly what is happening to my complaint?"

If NO:

**Fix the UX.**

Then ask:

> "Can a judge understand the innovation within 60 seconds?"

If NO:

**Simplify the demo.**

Then ask:

> "Can we demonstrate a complete grievance journey in two minutes?"

If NO:

**Cut scope.**

---

## 43. FINAL NORTH STAR

Build a system where the citizen can say:

> "I told the system my problem in my own language.
>
> It figured out who should handle it.
>
> It told me why, gave them a deadline, stopped them from endlessly transferring it, checked whether their proof actually showed the problem was fixed, and showed me everything that happened.
>
> And if they got it wrong, I could challenge the decision."

That is the product.

The accountability engine is how we deliver it.

The AI is the intelligence layer.

The rules are the enforcement layer.

The human reviewers are the safety layer.

The audit trail is the trust layer.

And the citizen experience is the reason the entire system exists.

---

# START NOW

Read the repository.

Read all five context documents.

Inspect the existing implementation.

Do not overwrite useful existing work.

Then produce the concise assessment requested above and begin implementing the highest-priority missing pieces.

Optimize relentlessly for:

**CITIZEN VALUE**
+
**TRANSPARENCY**
+
**TRUST**
+
**DEMONSTRABILITY**

while keeping the architecture simple enough to finish within the hackathon deadline.

---

## 44. CITIZEN LOGIN, SESSION & AUTHENTICATION

Authentication is part of the citizen experience.

The goal is not merely to demonstrate JWT authentication.

The goal is:

> **"The citizen should not have to fight the government portal before they can report a problem."**

Government-service portals can create friction through repeated login, unexpected session expiry, OTP interruptions, and loss of form progress.

The platform should provide a simple, reliable authentication experience.

For the detailed authentication specification, also read:

`CPGRAMS_AUTH_LOGIN_SESSION.md`

### Authentication Architecture

Use:

- FastAPI authentication
- JWT access tokens
- Server-side session records
- Role-based authorization
- Secure cookie-based token storage where practical
- SQLite session store for the PoC

### Access Token

Use a short-lived JWT:

- TTL: **10 minutes**
- Minimal claims
- `sub` → user ID
- `role`
- `session_id`
- `iat`
- `exp`

Do **not** put sensitive citizen information into the JWT.

### Session Management

Maintain a server-side session record containing:

- session ID
- user ID
- created timestamp
- last activity
- expiry
- revoked status
- refresh information

Use sliding activity.

**Do not issue a new JWT on every button click.**

Instead:

```text
User activity
 ↓
API request
 ↓
Session activity updated
 ↓
If access token is close to expiry
 ↓
Refresh / rotate token
 ↓
Continue session
```

Recommended prototype behaviour:

- Access token TTL: 10 minutes
- Idle session timeout: configurable
- Absolute session lifetime: configurable

The server-side session should remain the authoritative session state. The JWT is the short-lived credential used to authenticate API requests.

### Session Expiry UX

Never abruptly destroy an in-progress complaint.

If the session is close to expiry:

```text
🔐 Your session is about to expire.

We've saved your complaint draft.

[ Continue Session ]
```

If re-authentication is required:

```text
Your session has expired.

Your complaint draft has been saved securely.

[ Sign in again ]
```

After successful authentication:

```text
✓ Welcome back.

Your complaint draft has been restored.
```

This is an important citizen-first UX feature.

### Login UX

Keep the PoC login simple.

Example:

```text
Welcome to Grievance

Mobile number
[ +91 XXXXX XXXXX ]

[ Send OTP ]

──────── OR ────────

[ Continue with Demo Account ]
```

Do not implement real government identity integration unless explicitly required.

Use clearly labelled synthetic/demo accounts.

### Roles

Support:

- `CITIZEN`
- `OFFICER`
- `GRIEVANCE_OFFICER`
- `SUPERVISOR`
- `VERIFICATION_AGENT`

Authorization must be enforced by the FastAPI backend.

Do **not** rely on frontend UI hiding buttons as a security mechanism.

### Security Principles

- Never store sensitive citizen data inside JWT claims.
- Prefer `HttpOnly + Secure + SameSite` cookies for browser authentication.
- Validate JWT signature and expiry on every protected request.
- Validate session existence and revocation server-side.
- Rotate refresh/session credentials where appropriate.
- Revoke sessions on logout.
- Do not expose tokens unnecessarily to JavaScript.
- Use synthetic citizen/officer data for the PoC.
- Clearly distinguish demo authentication from real government identity verification.

### Citizen-First Principle

Authentication should disappear into the background.

The citizen should think:

> **"I logged in and my complaint is safe."**

Not:

> **"Why did the government website log me out again?"**

The authentication system exists to protect the citizen's complaint and identity while minimizing friction.

### Implementation Priority

Authentication is important, but it must not consume the time required for the core grievance journey.

Priority:

1. Basic citizen login
2. Protected routes
3. Server-side session
4. 10-minute JWT
5. Sliding refresh/activity
6. Draft preservation
7. Role-based backend authorization
8. Session-expiry UX

Do not build a production identity provider.

The authentication layer should be believable, secure-by-design, and polished enough to support the citizen journey.
