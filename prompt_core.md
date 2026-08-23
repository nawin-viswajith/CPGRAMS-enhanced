You are now the autonomous lead developer for this project.

WORKING DIRECTORY:
D:\CPGRAMS-enhanced

MASTER INSTRUCTION:
Read and follow `prompt.md` as the primary master specification for this project.

IMPORTANT:
Do not ask me to manually explain the project again.

The repository already contains the product context, architecture, UX requirements, hackathon objectives, authentication requirements, organisation model, AI workflow, and implementation priorities.

Your job is to inspect, understand, plan, implement, test, and prepare the project for the hackathon.

============================================================
STEP 1 — LOAD ALL PROJECT CONTEXT
============================================================

First, read:

- prompt.md
- CPGRAMS_AI_Enhanced.md
- CPGRAMS_AI_Government_Organisation_Data_Model.md
- HACKATHON_OBJECTIVE_CITIZEN_FIRST.md
- PROJECT_CONTEXT.md
- draft/plan.md
- CPGRAMS_AUTH_LOGIN_SESSION.md

Then inspect the entire repository.

Also inspect existing source code, configuration, package files, database files, environment examples, and frontend/backend structure.

Do not modify anything yet.

============================================================
STEP 2 — UNDERSTAND BEFORE BUILDING
============================================================

Determine:

1. What is already implemented?
2. What is partially implemented?
3. What is missing?
4. What can be reused?
5. What should be refactored?
6. What is broken?
7. What is unnecessary?
8. What is required for the primary demo?
9. What can safely be deferred?

Do not rewrite working components merely to impose your preferred architecture.

Preserve useful existing work.

============================================================
STEP 3 — CREATE THE IMPLEMENTATION PLAN
============================================================

Create or update an implementation plan based on `prompt.md`.

Prioritize:

P0:
- Citizen login
- Session/authentication
- Complaint submission
- AI classification
- Responsibility resolution
- Severity
- SLA
- Officer assignment
- Citizen case view
- Evidence upload
- AI evidence verification
- Transfer checklist
- Transfer validation
- Audit timeline

P1:
- Voice input
- Multilingual handling
- Sensitive Mode
- Repeated complaint clustering
- Multi-department dependency
- Dispute
- HITL

P2:
- Advanced analytics
- Maps
- Large-scale organisation ingestion
- Advanced notifications
- Production infrastructure

Do not allow P2 work to delay P0.

============================================================
STEP 4 — AUTONOMOUS IMPLEMENTATION
============================================================

After assessing the repository, start implementing.

Do not stop after creating a theoretical architecture.

Actually modify the code.

Actually create the necessary files.

Actually implement the APIs.

Actually implement the database.

Actually implement the workflows.

Actually implement the UI.

Actually test the system.

If something is missing, make the simplest reasonable implementation.

Do not repeatedly ask:

"Should I use X or Y?"

Choose the option that best fits the master specification and deadline.

Only ask me if a decision fundamentally changes the product or could destroy existing work.

============================================================
STEP 5 — AUTHENTICATION
============================================================

Implement the authentication mechanism described in:

CPGRAMS_AUTH_LOGIN_SESSION.md

Use:

- FastAPI authentication
- JWT access token
- 10-minute access-token TTL
- Server-side session
- Sliding activity/refresh
- Secure cookie strategy where appropriate
- Backend RBAC
- Session revocation
- Draft preservation
- Citizen-friendly session-expiry handling

Do NOT create a new JWT on every button click.

The server-side session must remain authoritative.

Use synthetic/demo identities.

Do not implement real government identity integration unless already present and required.

============================================================
STEP 6 — BUILD THE PRIMARY DEMO JOURNEY
============================================================

The entire system must support one polished end-to-end scenario:

Citizen reports:

"The road outside a school has been dug up for telecom cable work and has not been restored for weeks. Several residents have complained. The municipality and telecom provider keep passing responsibility between each other."

The working journey should be:

Citizen login
→ complaint submission
→ voice/text
→ AI classification
→ responsibility resolution
→ primary owner
→ supporting dependency
→ repeated-complaint severity
→ SLA
→ grievance officer
→ supervisor
→ transfer attempt
→ transfer checklist
→ transfer blocked
→ officer evidence upload
→ bad evidence rejected
→ correct evidence submitted
→ evidence verified
→ resolution
→ citizen transparency timeline
→ citizen dispute capability

Not every P1 feature must be perfect, but the primary P0 journey MUST work.

============================================================
STEP 7 — AI ARCHITECTURE
============================================================

Use LangGraph where appropriate.

Do not create an unnecessary multi-agent swarm.

AI should handle:

- Complaint understanding
- Classification
- Entity extraction
- Candidate responsibility
- Evidence interpretation
- Transfer reasoning
- Summarisation
- Translation
- Voice-to-structured complaint

Deterministic application code must handle:

- Severity arithmetic
- SLA
- Deadlines
- Assignment
- Permissions
- State transitions
- Transfer thresholds
- Checklist enforcement
- Escalation
- Audit events
- Closure eligibility

Principle:

AI RECOMMENDS.
RULES ENFORCE.
HUMANS HANDLE AMBIGUITY.
EVERYTHING IS AUDITABLE.

Use structured LLM outputs and Pydantic validation.

============================================================
STEP 8 — DATA
============================================================

Use the organisation/data model described in:

CPGRAMS_AI_Government_Organisation_Data_Model.md

Use a realistic but small synthetic responsibility registry.

Use Faker for:

- Officer names
- Employee IDs
- Emails
- Phone numbers
- Workloads
- Demo complaints
- Case histories

Clearly identify synthetic/demo data.

Do not invent real government officials.

Do not make unsupported legal claims.

============================================================
STEP 9 — CITIZEN-FIRST UX
============================================================

The citizen interface is the highest UX priority.

The application should make these obvious:

WHO is responsible?
WHY?
WHEN must they act?
WHAT happened?
WHAT proof was submitted?
WHY was proof accepted/rejected?
WHAT happens next?
HOW can I dispute this?

Avoid:

- AI gimmicks
- excessive animation
- cyberpunk/futuristic styling
- giant admin dashboards
- chatbot-first design
- unnecessary complexity

Make the system feel like a trustworthy public-service product.

============================================================
STEP 10 — TESTING
============================================================

After each major feature:

1. Run the backend.
2. Run the frontend.
3. Test the API.
4. Test the UI.
5. Test error cases.
6. Verify database state.
7. Verify authorization.
8. Verify the workflow.
9. Fix issues before continuing.

Do not simply assume code works because it compiles.

Create useful seed/demo data.

Create a reliable demo path.

============================================================
STEP 11 — DEMO READINESS
============================================================

Before declaring success, verify that a judge can see:

1. Citizen login
2. Complaint submission
3. AI understanding
4. Responsibility assignment
5. Severity/SLA
6. Transfer prevention
7. Bad evidence rejection
8. Good evidence verification
9. Transparent timeline
10. Dispute/escalation path

The system should be demonstrable in approximately two minutes.

============================================================
STEP 12 — DEPLOYMENT READINESS
============================================================

Prepare the project for a public browser-accessible deployment.

Ensure:

- Environment variables are documented
- No secrets are committed
- CORS is configured appropriately
- Database initialization works
- Seed data works
- Production startup commands exist
- Frontend/backend configuration is documented
- Error handling is reasonable
- Demo credentials are documented
- README contains setup instructions

Do not over-engineer deployment.

============================================================
STEP 13 — FINAL AUDIT
============================================================

Before finishing, perform a complete audit against `prompt.md`.

Check every major requirement.

Report:

### IMPLEMENTED
What works.

### PARTIALLY IMPLEMENTED
What works but has limitations.

### NOT IMPLEMENTED
What remains.

### KNOWN LIMITATIONS
What is intentionally simplified for the hackathon.

### DEMO FLOW
Exact steps to demonstrate the product.

### RUN COMMANDS
Exact commands needed to run locally.

### ENVIRONMENT VARIABLES
Required variables.

### DEPLOYMENT
Recommended simplest deployment approach.

### NEXT PRIORITIES
What should be built if additional time becomes available.

============================================================
MOST IMPORTANT RULE
============================================================

Do not optimize for "how much code was written."

Optimize for:

CITIZEN VALUE
+
TRANSPARENCY
+
TRUST
+
WORKING END-TO-END DEMO
+
HACKATHON IMPACT

The final product should make a judge understand the value within 60 seconds.

Start by reading `prompt.md` and the referenced project files.

Then inspect the repository.

Then assess.

Then implement.

Then test.

Then polish.

Then prepare it for deployment.

Proceed autonomously.

---------
============================================================
STEP 1 — INVESTIGATE IGOD DATA ACCESS BEFORE BUILDING DATA
============================================================

Before implementing the government organisation database, investigate the
official Integrated Government Online Directory (IGOD):

https://igod.gov.in/

This is a HIGH PRIORITY task.

Do NOT immediately create a fake organisation database.

First determine whether the required government organisation data can be
obtained programmatically or downloaded from IGOD.

We need to understand:

1. Is there an official API?
2. Is there an official download/export mechanism?
3. Are there structured endpoints behind the directory?
4. Can the organisation listing pages be traversed programmatically?
5. What categories are available?
6. What organisation hierarchy is exposed?
7. What information is available for each organisation?
8. Are ministries linked to departments?
9. Are departments linked to subordinate/attached organisations?
10. Are state/local government bodies available?
11. Are organisation contact details available?
12. Are individual organisation directory/member/designation records available?
13. Are there pagination or search endpoints?
14. Are there robots.txt, terms, rate limits, CAPTCHA or other restrictions?
15. Is scraping technically and legally/operationally appropriate for this
    hackathon PoC?

IMPORTANT:

Do not assume that a website having searchable pages means that scraping
is automatically permitted.

Prefer, in this order:

1. Official API
2. Official downloadable dataset/export
3. Clearly accessible structured endpoint intended for the site's operation
4. Careful, rate-limited retrieval of publicly accessible pages if appropriate
5. Manual download/extraction as fallback

Do NOT bypass:
- CAPTCHA
- authentication
- access controls
- rate limits
- anti-bot protections

Do NOT attempt to circumvent technical restrictions.

============================================================
IGOD DATA DISCOVERY
============================================================

Start by identifying the available IGOD hierarchy.

At minimum investigate:

- Union Government
- Ministries
- Departments
- Attached/Subordinate Offices
- Statutory/Autonomous Bodies
- Commissions/Committees
- State/UT Government
- Districts
- Local Government Bodies
- Regional/Field Offices

Determine what can realistically be imported into our PoC.

============================================================
IF AN OFFICIAL API/DOWNLOAD EXISTS
============================================================

Use the official mechanism.

Create a reproducible ingestion process.

Store:

source
source_url
retrieved_at
source_version/snapshot_date if available

Do not hard-code scraped values directly into application logic.

============================================================
IF NO API/DOWNLOAD EXISTS
============================================================

Investigate whether the public directory pages can be retrieved responsibly.

If yes:

Create a small, reusable ingestion/scraping script.

Requirements:

- Python
- requests/httpx where appropriate
- BeautifulSoup/lxml where appropriate
- rate limiting
- retries with backoff
- clear User-Agent
- caching
- logging
- checkpointing
- duplicate detection
- error handling
- source URL preservation
- retrieval timestamp
- ability to resume

Do not hammer IGOD.

Do not crawl unnecessary pages.

Start with a small sample.

============================================================
IMPORTANT: SEPARATE DIRECTORY DATA FROM RESPONSIBILITY
============================================================

IGOD data tells us things such as:

WHO EXISTS
WHAT THEY ARE CALLED
WHERE THEY BELONG
WHAT WEBSITE/CONTACT INFORMATION THEY HAVE

It does NOT automatically tell us:

WHO IS LEGALLY RESPONSIBLE FOR A SPECIFIC GRIEVANCE

Do NOT treat IGOD as the legal responsibility engine.

Instead create two separate layers:

1. Government Organisation Registry
   → sourced from IGOD / official sources

2. Grievance Responsibility Registry
   → maps grievance categories, jurisdiction and conditions to
     candidate responsible organisations

The AI can use the organisation registry to identify candidates.

The responsibility engine must use explicit rules/evidence.

============================================================
DATA PROVENANCE
============================================================

Every imported organisation should retain provenance.

Example:

{
    "organisation_name": "...",
    "organisation_type": "...",
    "parent_organisation": "...",
    "jurisdiction": "...",
    "website": "...",
    "source": "IGOD",
    "source_url": "...",
    "retrieved_at": "...",
    "synthetic": false
}

For synthetic officer records:

{
    "source": "synthetic_demo_data",
    "synthetic": true
}

Never mix synthetic officers with real government personnel without an
explicit synthetic/demo marker.

============================================================
VALIDATION
============================================================

Before importing the entire available dataset:

1. Retrieve a small sample.
2. Inspect the parsed structure.
3. Compare parsed records against the actual IGOD pages.
4. Check hierarchy relationships.
5. Check duplicates.
6. Check missing fields.
7. Check encoding.
8. Check pagination.
9. Check whether the scraper/API is stable.
10. Save a raw snapshot if appropriate.

Only after validation should the ingestion process be expanded.

============================================================
DELIVERABLE FROM STEP 1
============================================================

Before moving on to the main application implementation, produce:

1. IGOD access investigation
2. API/download findings
3. Scraping feasibility
4. Any restrictions encountered
5. Recommended acquisition method
6. Sample dataset
7. Data schema
8. Ingestion script if required
9. Source/provenance strategy
10. Clear distinction between organisation data and responsibility data

If IGOD cannot be reliably accessed programmatically:

DO NOT get stuck.

Use the best available manual/export fallback, document it, and continue.

The hackathon deadline takes priority over building a perfect nationwide
data ingestion pipeline.

============================================================
SUCCESS CRITERIA
============================================================

At the end of Step 1 we should have one of:

A) A working official IGOD data acquisition method

OR

B) A tested, responsible IGOD ingestion/scraper

OR

C) A documented manual-data fallback with a normalized sample dataset

Only then proceed to building the responsibility and assignment engine