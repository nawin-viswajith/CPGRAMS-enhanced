# PROJECT CONTEXT — CPGRAMS AI / Public Grievance Accountability Platform

> **Purpose of this file:** Give the coding AI agent the complete product, architecture, UX, data, AI-workflow, and hackathon context before it starts implementing or modifying the project.
>
> Treat this as the **product north star and implementation context**, not as a request to blindly implement every idea. Make sensible engineering decisions, preserve the core concepts, and prioritize a polished, reliable PoC over unnecessary complexity.

---

# 1. HACKATHON CONTEXT

This project is being built for the **Build What Moves India** hackathon associated with Varun Mayya × OpenAI.

The hackathon is focused on rethinking public-service platforms from the perspective of an everyday citizen.

The important submission requirements communicated in the kickoff are:

- A **live public browser-accessible link**
- A **2-minute video**
  - ~1 minute demo
  - ~1 minute explanation
- A **250-word project summary**
- Partner/team email IDs for verification
- Initial submission deadline: **August 28, 2026, 8:00 PM IST**
- Shortlisted participants may receive mentorship for the next round
- Round-two updated projects are due September 7
- Finalists are expected to present live

The host emphasizes:

- Ideas over unnecessary code complexity
- Citizen-facing interfaces and interactions
- Useful features that solve real public-service problems
- Avoiding unnecessary "bells and whistles"
- Building a comprehensive Proof of Concept rather than merely a technical backend

## Implication for this project

Do NOT optimize for:

> "How sophisticated can our backend architecture be?"

Optimize for:

> **"Can a citizen immediately understand how this is better than today's grievance process?"**

The technology exists to make the citizen experience believable, transparent, and enforceable.

---

# 2. PRODUCT VISION

## Working concept

**CPGRAMS AI — Transparent, Accountable, Evidence-Driven Grievance Resolution**

The core idea is:

> **A grievance system should not merely accept a complaint. It should continuously verify that the complaint has been assigned to the right authority, acted upon within a defined SLA, supported by valid evidence, and prevented from disappearing through arbitrary transfers or fake closures.**

The platform introduces an accountability layer on top of a traditional grievance workflow.

---

# 3. THE CENTRAL PRODUCT PRINCIPLE

The system should answer five questions for every complaint:

```text
1. Who is responsible?

2. Who is actually assigned?

3. By when must they act?

4. Is the submitted proof actually valid?

5. What happens if they do not act?
```

This is the product.

Everything else should support these questions.

---

# 4. CORE DIFFERENTIATOR

A conventional grievance platform largely does:

```text
Citizen
  ↓
Complaint
  ↓
Department
  ↓
Status
  ↓
Closed
```

Our system does:

```text
Citizen
  ↓
AI understands complaint
  ↓
Responsibility Registry identifies owner
  ↓
Jurisdiction validated
  ↓
Primary organisation + dependencies identified
  ↓
Grievance Officer + Supervisor assigned
  ↓
Severity calculated
  ↓
SLA calculated
  ↓
Officer action
  ↓
Evidence submitted
  ↓
AI verifies evidence
  ↓
Rules decide whether closure is allowed
  ↓
HITL if AI/evidence decision is disputed
  ↓
Audit trail
  ↓
Citizen can dispute / appeal
```

---

# 5. CORE FEATURES

## Feature 1 — Intelligent Initial Assignment

When a complaint is registered:

```text
Complaint
   ↓
AI classification
   ↓
Category
   ↓
Location / jurisdiction
   ↓
Responsibility Registry
   ↓
Primary organisation
   ↓
Primary team
   ↓
Grievance Officer
   ↓
Supervisor
```

The initial assignment should NOT be a pure LLM hallucination.

AI should identify and interpret the complaint.

The database/rules should validate responsibility and retrieve eligible officers.

---

# 6. ORGANISATION + RESPONSIBILITY MODEL

Separate:

## A. Organisation Registry

Answers:

> Who exists?

Use official government organisational structure as the seed.

Primary source:

**Integrated Government Online Directory (IGOD)**

Official:

- https://igod.gov.in/
- https://igod.gov.in/ug/E002/organizations
- https://igod.gov.in/ug/E003/organizations
- https://igod.gov.in/categories

IGOD is useful for:

- Ministries
- Departments
- Attached/Subordinate Offices
- Commissions
- Statutory/Autonomous Bodies
- Divisions/Units/Wings
- Regional/Field Offices
- Other government organisation categories

Do not assume IGOD is itself a complete legal grievance-responsibility database.

---

## B. Responsibility Registry

Answers:

> Who should handle this type of problem?

Example:

```text
ROAD_DAMAGE
    ↓
Road-owning authority = PRIMARY
Telecom Provider = SUPPORTING/DEPENDENCY
```

Responsibility records should have:

```text
category
subcategory
keywords
primary organisation
supporting organisations
jurisdiction
required role
default SLA
transfer rules
required evidence
source
source URL
confidence
effective date
```

---

## C. Officer Registry

Answers:

> Who should handle this specific case?

Use realistic government designations and role types.

For the PoC:

- Names are synthetic
- Employee IDs are synthetic
- Phone numbers are synthetic
- Emails are synthetic
- Workloads are synthetic

Use **Faker**.

Clearly label the environment:

```text
DEMO / SYNTHETIC DATA
```

Do not present fake people as real government officers.

---

# 7. GOVERNMENT ORGANISATION GRAPH

Represent organisations as a graph/tree rather than a flat table.

Example:

```text
Government of India
│
├── Ministry
│   │
│   ├── Department
│   │
│   ├── Attached / Subordinate Office
│   │
│   ├── Division / Unit / Wing
│   │
│   ├── Regional / Field Office
│   │
│   └── Statutory / Autonomous Body
│
└── State / Local Government Organisation
```

Every organisation should have:

```text
parent_organization_id
```

This allows traversal:

```text
Officer
  ↓
Team
  ↓
Division
  ↓
Field Office
  ↓
Department
  ↓
Ministry
```

---

# 8. OFFICER ROLES

Keep `designation` separate from `role_type`.

Possible designations:

```text
Secretary
Additional Secretary
Joint Secretary
Director
Deputy Secretary
Under Secretary
Section Officer
Assistant-level officer
Deputy Director
Regional Officer
Field Officer
```

Do not hard-code these as universal truths. They are prototype examples.

Use role types:

```text
NODAL_GRIEVANCE_OFFICER
GRIEVANCE_OFFICER
SUPERVISORY_OFFICER
DESIGNATED_OFFICER
CASE_OFFICER
SECTION_OFFICER
FIELD_OFFICER
ACTION_TEAM_LEAD
ACTION_TEAM_MEMBER
APPELLATE_AUTHORITY
REVIEW_OFFICER
VERIFICATION_OFFICER
AUDIT_OFFICER
```

AI/system roles:

```text
AI_ROUTER
AI_EVIDENCE_VERIFIER
AI_TRANSFER_VERIFIER
HITL_REVIEWER
SYSTEM_ADMIN
```

Important:

```text
designation != role_type
```

Example:

```text
designation:
Deputy Secretary (Public Grievances)

role_type:
GRIEVANCE_OFFICER
```

---

# 9. DATABASE MODEL

For the PoC, keep the database simple.

Use:

**SQLite + SQLAlchemy**

Recommended core tables:

```text
organizations
teams
officers
jurisdictions

responsibility_rules

grievances
grievance_assignments

severity_events
sla_rules

transfer_requests
transfer_checklists

evidence
evidence_reviews

appeals
audit_events
```

Optional later:

```text
organization_contacts
government_documents
dependency_links
citizen_privacy_preferences
```

Do not build a massive production schema unless it directly helps the demo.

---

# 10. ORGANIZATIONS TABLE

Suggested fields:

```text
id
parent_organization_id
name
short_name
organization_type
level
ministry_id
department_id
state_code
district_code
jurisdiction_type
jurisdiction_value
official_website
source
source_url
active
effective_from
effective_to
created_at
updated_at
```

Possible `organization_type`:

```text
MINISTRY
INDEPENDENT_DEPARTMENT
DEPARTMENT
ATTACHED_OFFICE
SUBORDINATE_OFFICE
DIVISION
UNIT
WING
REGIONAL_OFFICE
FIELD_OFFICE
STATUTORY_BODY
AUTONOMOUS_BODY
COMMISSION
PSU
STATE_DEPARTMENT
DISTRICT_OFFICE
LOCAL_BODY
OTHER
```

---

# 11. OFFICERS TABLE

Suggested:

```text
id
organization_id
team_id
name
designation
role_type
employee_code
email
phone
reports_to_officer_id
jurisdiction
active
effective_from
effective_to
```

The reporting relationship is represented by:

```text
reports_to_officer_id
```

---

# 12. TEAMS TABLE

```text
id
organization_id
parent_team_id
name
team_type
jurisdiction
supervisor_officer_id
active
```

Example:

```text
Municipal Corporation
└── Roads Division
    ├── Road Maintenance Team A
    └── Road Maintenance Team B
```

---

# 13. RESPONSIBILITY RULES

Suggested:

```text
id
grievance_category
sub_category
keywords
primary_organization_id
secondary_organization_id
primary_team_id
jurisdiction_type
jurisdiction_value
responsibility_type
transfer_allowed
transfer_conditions
required_evidence
default_sla_hours
source
source_url
confidence
effective_from
effective_to
active
```

Possible responsibility types:

```text
PRIMARY
SECONDARY
SUPPORTING
JOINT
ESCALATION
REGULATORY
ADVISORY
```

---

# 14. JURISDICTION

Responsibility can change based on location.

Represent:

```text
Country
  ↓
State
  ↓
District
  ↓
City / Locality
  ↓
Zone / Ward
  ↓
Local Office
```

Possible fields:

```text
id
type
name
state
district
locality
postal_code
parent_jurisdiction_id
organization_id
```

---

# 15. COMPLAINT FLOW

The complaint lifecycle should be explicit.

```text
SUBMITTED
    ↓
CLASSIFYING
    ↓
ROUTED
    ↓
ASSIGNED
    ↓
ACTION_PENDING
    ↓
ACTION_IN_PROGRESS
    ↓
EVIDENCE_SUBMITTED
    ↓
EVIDENCE_REVIEW
    ├── PASS → RESOLUTION_PENDING / RESOLVED
    ├── FAIL → ACTION_IN_PROGRESS
    └── DISPUTED → HITL_REVIEW
```

Additional states:

```text
TRANSFER_REQUESTED
TRANSFER_BLOCKED
TRANSFER_APPROVED
ESCALATED
APPEALED
REOPENED
```

Do not allow arbitrary status changes.

---

# 16. SEVERITY ENGINE

Severity is based on repetitive complaints and other signals.

The user requirement:

> Repetitive complaints from unique users, same area, same reason, same period increase severity.

Build a configurable **100-point or greater scoring system**.

Example:

```text
Unique complainants in same area      +20
Repeated same category                +15
Same locality                         +15
Repeated within time window           +15
Existing unresolved complaints        +15
Previous SLA violations               +10
Previous transfer attempts            +10
```

Total:

```text
100
```

The system may support >100 if future rules require it.

### Critical principle

**Do not let the LLM perform the final arithmetic.**

Use:

```text
LLM
 ↓
Extract signals
 ↓
Deterministic scoring engine
 ↓
Final severity
```

This makes the result auditable.

---

# 17. SLA / DURATION ENGINE

Severity determines urgency.

Example:

```text
90+    → Critical → 24h
75–89  → High     → 48h
50–74  → Medium   → 72h
0–49   → Normal   → 120h
```

These are prototype defaults only.

Make SLA rules configurable.

The complaint should display:

```text
SLA
48 hours

Deadline:
26 Aug 2026, 4:30 PM

Time remaining:
11h 32m
```

---

# 18. SLA FAILURE

If the responsible team does not update the case before the deadline:

```text
SLA expires
    ↓
Assigned Grievance Officer notified
    ↓
Follow-up deadline created
    ↓
Supervisor notified if still unresolved
    ↓
Escalation
```

The system should create an audit event for each escalation.

---

# 19. EVIDENCE VERIFICATION

This is one of the main AI features.

Problem:

> Officers may upload generic PDFs, blank files, unrelated documents, stock photos, or "Action Initiated" letters to close a complaint.

Solution:

**AI Resolution Verifier**

Input:

```text
Original citizen complaint
+
Officer response
+
PDF / image evidence
```

AI evaluates:

```text
Relevance
Completeness
Specificity
Location consistency
Problem-to-evidence match
Whether claimed action is actually demonstrated
```

Example output:

```json
{
  "valid": false,
  "relevance_score": 31,
  "missing_requirements": [
    "Location-specific proof",
    "Evidence of road restoration"
  ],
  "reason": "The submitted document is a generic action-taken letter and does not demonstrate resolution."
}
```

### Enforcement

If invalid:

```text
DO NOT CLOSE
```

If valid:

```text
ALLOW RESOLUTION WORKFLOW
```

If disputed:

```text
HITL
```

---

# 20. HUMAN-IN-THE-LOOP

If valid evidence is submitted but the AI rejects it, or if a decision is disputed:

```text
HITL activated
    ↓
At least 2 grievance/review officers
    ↓
Independent validation
    ↓
Approve / Reject
    ↓
Audit trail
```

For the PoC, simulate two reviewers.

Example:

```text
Reviewer 1:
APPROVE

Reviewer 2:
APPROVE

Final:
APPROVED
```

or:

```text
Reviewer 1:
REJECT

Reviewer 2:
APPROVE

Final:
ESCALATE / MANUAL REVIEW
```

Do not pretend this is an actual statutory process unless supported by an authoritative rule. It is the prototype's accountability mechanism.

---

# 21. MULTI-DEPARTMENT RESPONSIBILITY

Major problem:

> A complaint can span multiple departments, causing endless transfer ping-pong.

Example:

```text
Road construction
+
Telecom cable laying
```

Instead of:

```text
Municipality → Telecom
Telecom → Municipality
Municipality → Telecom
...
```

create:

```text
Parent Complaint
      ↓
Primary Owner
      ↓
Supporting Dependencies
```

Example:

```text
PRIMARY:
Municipal Corporation

DEPENDENCY:
Telecom Provider
```

The citizen sees one complaint.

Internally the system manages synchronized sub-responsibilities.

---

# 22. RESPONSIBILITY REGISTRY CHECK

Before first assignment:

```text
Complaint
   ↓
Organisation Registry
   ↓
Responsibility Registry
   ↓
Jurisdiction
   ↓
Primary Owner
```

If a responsibility mapping exists:

```text
Use it.
```

If no mapping exists:

```text
Flag uncertainty
   ↓
Secondary source / verification
   ↓
Human verification if necessary
```

Do not hallucinate government responsibility.

---

# 23. TRANSFER GATE

When a ministry/organisation tries to transfer a ticket:

```text
Transfer requested
       ↓
Predefined checklist
       ↓
AI validation
       ↓
APPROVE / BLOCK
```

Checklist examples:

```text
☐ Current organisation has confirmed non-responsibility
☐ Target organisation is responsible
☐ Jurisdiction matches
☐ Transfer reason provided
☐ Supporting evidence attached if required
☐ Responsibility record supports transfer
```

If required information is missing:

```text
BLOCK TRANSFER
```

If documents are required:

```text
Request document
```

Then AI validates the document.

---

# 24. REPEATED TRANSFER DETECTION

Example:

```text
Transfer #1 → Normal
Transfer #2 → Warning
Transfer #3 → Verification Agent
Transfer #4 → Escalation
```

These thresholds should be configurable.

After repeated transfers, a verification agent should see:

- Full complaint
- All transfer attempts
- Transfer reasons
- Checklist answers
- Uploaded evidence
- Responsibility rules
- AI decisions

Then notify/escalate to the grievance officer.

---

# 25. PRIVACY-SHIELDED / SENSITIVE MODE

Problem:

A citizen may fear retaliation after complaining against:

- Local authority
- Contractor
- Local business/service provider
- Local corruption/fraud

Prototype feature:

```text
☑ Sensitive / Privacy-Shielded Mode
```

The agency-facing interface should show only what is operationally necessary.

Example:

```text
Citizen identity:
PROTECTED

Phone:
PROTECTED

Address:
REDACTED / LIMITED

Complaint location:
AVAILABLE IF REQUIRED FOR ACTION
```

Do not claim actual end-to-end encrypted proxy infrastructure unless it is implemented.

For the PoC, demonstrate:

```text
Citizen UI
     ↓
Privacy layer
     ↓
Agency view
```

with redacted fields.

---

# 26. DISPUTE / APPEAL

If the case is marked resolved but the citizen disagrees:

```text
RESOLVED
   ↓
Citizen: "This is not resolved"
   ↓
DISPUTE / APPEAL
   ↓
Head / senior grievance review
   ↓
Checklist + evidence workflow
   ↓
HITL / decision
   ↓
REOPEN or CONFIRM
```

The citizen should clearly see:

```text
[ Dispute Resolution ]
```

rather than being forced to submit an entirely new complaint.

---

# 27. AUDIT TRAIL

Every meaningful event should be recorded.

Example:

```text
23 Aug 10:21
✓ Complaint registered

23 Aug 10:22
🤖 AI classified complaint

23 Aug 10:22
🤖 Responsibility identified

23 Aug 10:23
✓ Officer assigned

23 Aug 14:11
⚠ Transfer requested

23 Aug 14:12
🤖 Transfer validation

23 Aug 14:12
❌ Transfer blocked

23 Aug 16:30
📎 Evidence submitted

23 Aug 16:31
🤖 Evidence rejected

Reason:
Generic document; insufficient proof.
```

This is critical to the transparency story.

---

# 28. AI ARCHITECTURE

Use:

**LangGraph + OpenAI API**

But do not create an unnecessary multi-agent swarm.

Use one main grievance workflow with focused AI nodes.

Example:

```text
                  COMPLAINT
                      │
                      ▼
               Intake / Parse
                      │
                      ▼
             Responsibility
                Resolver
                      │
                      ▼
              Severity Engine
                      │
                      ▼
             Assignment Engine
                      │
                      ▼
                 SLA Engine
                      │
                      ▼
                OFFICER ACTION
                      │
             ┌────────┴────────┐
             ▼                 ▼
         EVIDENCE           TRANSFER
         VERIFIER           VERIFIER
             │                 │
         ┌───┴───┐          ┌──┴──┐
         ▼       ▼          ▼     ▼
       PASS     FAIL      ALLOW  BLOCK
         │       │
         │       ▼
         │      HITL
         │
         ▼
      RESOLVE
```

---

# 29. WHAT AI SHOULD DO

AI is good for:

### Complaint understanding

```text
"What is the citizen actually complaining about?"
```

### Entity extraction

```text
road
telecom
location
contractor
water
electricity
etc.
```

### Classification

```text
category
subcategory
possible organisations
```

### Evidence reasoning

```text
Does this evidence actually prove resolution?
```

### Transfer reasoning

```text
Does this transfer request make sense?
```

### Summarisation

```text
Summarise the case for officers.
```

---

# 30. WHAT CODE / RULES SHOULD DO

Do NOT delegate deterministic enforcement to an LLM.

Application code should control:

```text
Severity arithmetic
SLA calculation
Deadline calculation
Officer eligibility
Workload calculation
Permissions
State transitions
Transfer thresholds
Required checklist fields
Audit events
Whether closure is technically allowed
```

Core principle:

> **AI recommends. Rules enforce.**

---

# 31. AI OUTPUTS MUST BE STRUCTURED

Do not consume free-form LLM text where a machine decision is required.

Use Pydantic models / JSON schema.

Example:

```json
{
  "category": "ROAD_INFRASTRUCTURE",
  "confidence": 0.94,
  "entities": [
    "road",
    "telecom_cable"
  ],
  "candidate_organizations": [
    "MUNICIPAL_CORPORATION",
    "TELECOM_PROVIDER"
  ]
}
```

Evidence:

```json
{
  "valid": false,
  "confidence": 0.91,
  "relevance_score": 31,
  "missing_requirements": [
    "Location-specific proof"
  ],
  "reason": "Generic action-taken document."
}
```

Transfer:

```json
{
  "approved": false,
  "confidence": 0.96,
  "missing_requirements": [
    "Evidence supporting target organisation responsibility"
  ],
  "reason": "Primary responsibility remains with current organisation."
}
```

---

# 32. RECOMMENDED TECH STACK

Because the developer already knows Python, FastAPI and LangGraph, use those.

## Frontend

```text
Next.js
TypeScript
Tailwind CSS
shadcn/ui
Recharts
```

## Backend

```text
FastAPI
Pydantic
SQLAlchemy
```

## Database

```text
SQLite
```

Use PostgreSQL later only if needed.

Do NOT introduce a new managed backend service simply because it is popular.

## AI

```text
LangGraph
OpenAI API
```

## Documents

```text
PyMuPDF
Pillow
python-multipart
```

## Synthetic data

```text
Faker
```

## Deployment

```text
Frontend → Vercel
Backend → Render / Railway / equivalent
```

Choose the deployment service the developer can configure fastest.

---

# 33. AVOID FOR THIS 2-DAY POC

Do NOT introduce unless absolutely necessary:

```text
Redis
Kafka
Celery
Kubernetes
Microservices
Pinecone
Elasticsearch
Complex event buses
Complex auth systems
Production-grade encryption infrastructure
Large-scale agent swarms
```

Do not spend hours building infrastructure that the judges cannot see.

---

# 34. DATA INGESTION STRATEGY

Do not build a perfect government scraper before the demo.

For the PoC:

```text
/data/government/
    organizations.json
    responsibility_rules.json
    officers.json
    teams.json
    demo_complaints.json
```

Use official organisational structure where practical.

Use Faker for:

```text
Officer names
Employee IDs
Phone numbers
Emails
Workload
Case history
```

Use curated prototype responsibility rules for around **20–30 high-value grievance categories**.

The demo does not require every Indian government organisation.

---

# 35. FRONTEND PRIORITY

Build two primary experiences.

## A. Citizen portal

The citizen should be able to:

```text
Submit complaint
Describe problem
Upload evidence
Enable Sensitive Mode
Track complaint
See owner
See SLA
See status
See reason for decisions
Dispute resolution
```

Example:

```text
┌───────────────────────────────────────────┐
│ CPGRAMS AI                                │
│                                           │
│ Describe your grievance                   │
│ ┌───────────────────────────────────────┐ │
│ │ The road near my house has been...    │ │
│ └───────────────────────────────────────┘ │
│                                           │
│ 📎 Attach evidence                        │
│                                           │
│ ☑ Sensitive / Privacy-Shielded Mode      │
│                                           │
│          [ Submit Grievance ]             │
└───────────────────────────────────────────┘
```

After submission:

```text
Complaint CPG-2026-00124

Category:
Road Infrastructure

Severity:
87 / 100

Primary Owner:
Municipal Corporation

Supporting:
Telecom Provider

Assigned:
Grievance Officer

SLA:
48 hours

Status:
ACTION PENDING
```

---

# 36. OFFICER DASHBOARD

The officer dashboard should show:

```text
Critical cases
Due today
Overdue
Transfer attempts
Evidence awaiting review
Appeals
```

Example:

```text
CRITICAL       12
DUE TODAY       7
OVERDUE         3
TRANSFERS       4
```

Then case cards.

---

# 37. INVESTIGATION SCREEN

This should be the strongest screen.

Show:

```text
Complaint
AI classification
Responsibility
Severity breakdown
SLA
Primary owner
Supporting dependencies
Assigned officer
Supervisor
Evidence
Transfer history
Audit timeline
```

Example:

```text
Complaint:
"The road outside XYZ school has been dug up
for telecom cable work and hasn't been restored."

AI Classification
Category: Road Infrastructure
Confidence: 94%

Responsibility
Primary: Municipal Corporation
Supporting: Telecom Provider

Severity
Unique complainants       +20
Same area                 +20
Same category             +15
Repeated period           +15
Unresolved history        +15
                         ----
                          85/100

SLA:
48 hours
```

---

# 38. THE DEMO SHOULD CENTRE ON ONE "NIGHTMARE" COMPLAINT

Do NOT demo 15 unrelated features.

Use one complaint that demonstrates the entire accountability chain.

Recommended story:

> "The road outside my house has been dug up for telecom cable work. The municipality says it is the telecom company's responsibility, while the telecom company says it is the municipality's responsibility. Multiple residents have complained for weeks."

Then show:

```text
1. AI understands it
2. Primary owner identified
3. Supporting dependency identified
4. Severity increases due to repeated complaints
5. SLA assigned
6. Officer assigned
7. Municipality attempts transfer
8. Transfer gate blocks unjustified transfer
9. Officer uploads generic PDF
10. AI rejects fake/irrelevant evidence
11. Officer uploads actual evidence
12. AI approves
13. Citizen sees transparent resolution
```

This is the core 2-minute demo.

---

# 39. THE KILLER UI MOMENT

When an officer attempts to transfer:

```text
TRANSFER REQUEST

Current:
Municipal Corporation

Target:
Telecom Provider

Checklist

☑ Jurisdiction checked
☑ Reason provided
☑ Responsibility reviewed
☐ Evidence of Telecom's primary responsibility
```

AI:

```text
❌ TRANSFER BLOCKED

Municipal Corporation remains the primary
responsible organisation based on the current
responsibility record.

Additional evidence is required to transfer.
```

This demonstrates the difference between a normal grievance system and this product.

---

# 40. SECOND KILLER UI MOMENT

Officer uploads:

```text
Action Initiated.pdf
```

System:

```text
AI Resolution Verification

Relevance: 21/100

❌ CLOSURE NOT PERMITTED

The submitted document does not demonstrate
that the reported road issue has been resolved.

Required:
• Location-specific proof
• Evidence of restoration
• Action corresponding to the original complaint
```

This directly addresses fake/irrelevant evidence.

---

# 41. THIRD KILLER UI MOMENT

Citizen sees:

```text
CASE TRANSPARENCY

Why was this assigned here?

✓ Location matched
✓ Category matched
✓ Responsibility record matched

Why is the deadline 48 hours?

Severity: 85/100
Repeated complaints detected
Same locality detected
Existing unresolved cases detected

Why isn't the case closed?

Submitted evidence did not demonstrate
actual resolution.
```

This is the transparency layer.

---

# 42. PRIVACY UI

Sensitive mode should be visible but simple.

Citizen:

```text
☑ Protect my identity from the responding agency
```

Agency:

```text
Citizen:
IDENTITY PROTECTED

Contact:
REDACTED

Operational location:
AVAILABLE
```

Do not overpromise actual cryptographic infrastructure in the PoC.

---

# 43. AUDITABILITY

Every AI decision should have:

```text
decision
confidence
input context
source/rule
timestamp
actor
```

Every human decision:

```text
actor
role
decision
reason
timestamp
```

Every transfer:

```text
from
to
reason
checklist
AI result
human override
timestamp
```

---

# 44. IMPORTANT UX PRINCIPLE

Do not make the citizen understand:

- LangGraph
- AI agents
- embeddings
- databases
- government ontology
- orchestration

The citizen should understand:

```text
WHO
WHEN
WHY
PROOF
WHAT IF THEY DON'T ACT
```

Technology should remain behind the interface.

---

# 45. 2-DAY MVP PRIORITY

## P0 — MUST HAVE

```text
✓ Citizen complaint submission
✓ AI classification
✓ Organisation/responsibility lookup
✓ Severity engine
✓ SLA
✓ Officer assignment
✓ Officer dashboard
✓ Evidence upload
✓ AI evidence verification
✓ Transfer checklist
✓ AI transfer validation
✓ Audit timeline
```

## P1 — SHOULD HAVE

```text
✓ Sensitive Mode
✓ Repeated complaint clustering
✓ Multi-department dependency display
✓ Citizen dispute
✓ HITL with 2 synthetic reviewers
```

## P2 — ONLY IF TIME REMAINS

```text
Advanced analytics
More government categories
Sophisticated maps
Advanced authentication
Complex notification infrastructure
Large-scale ingestion
```

Do not let P2 delay P0.

---

# 46. IMPLEMENTATION ORDER

Build in this order:

```text
1. Database models
2. Seed synthetic government data
3. Complaint API
4. LangGraph intake/classification
5. Responsibility resolver
6. Severity engine
7. SLA engine
8. Assignment engine
9. Citizen UI
10. Officer UI
11. Evidence verification
12. Transfer validation
13. Audit timeline
14. Sensitive Mode
15. HITL / dispute
16. Polish
17. Deployment
```

Do not start by building the scraper.

Do not start by building a complex agent framework.

Do not start with analytics.

---

# 47. CODING STYLE FOR THE AI AGENT

Prefer:

```text
small functions
typed models
explicit state
deterministic rules
structured LLM outputs
clear database relationships
simple APIs
```

Avoid:

```text
magic strings everywhere
huge monolithic files
LLM-controlled business logic
unnecessary abstractions
premature microservices
```

Every important decision should be reproducible.

---

# 48. LANGGRAPH STATE

A conceptual state could contain:

```python
class GrievanceState(TypedDict):
    grievance_id: str

    citizen_text: str
    location: dict

    category: str | None
    subcategory: str | None
    entities: list[str]

    candidate_organizations: list[str]

    primary_organization_id: str | None
    supporting_organization_ids: list[str]

    severity_score: int
    severity_factors: list[dict]

    sla_hours: int
    deadline: str | None

    assigned_officer_id: str | None
    supervisor_officer_id: str | None

    status: str

    evidence_ids: list[str]

    evidence_result: dict | None

    transfer_result: dict | None

    hitl_required: bool
```

Do not make the state unnecessarily huge.

---

# 49. API DESIGN

Example endpoints:

```text
POST   /api/grievances
GET    /api/grievances/{id}

POST   /api/grievances/{id}/classify
POST   /api/grievances/{id}/assign

GET    /api/officers/{id}/dashboard

POST   /api/grievances/{id}/evidence
POST   /api/grievances/{id}/verify-evidence

POST   /api/grievances/{id}/transfer
POST   /api/grievances/{id}/validate-transfer

POST   /api/grievances/{id}/dispute
POST   /api/grievances/{id}/hitl-review

GET    /api/grievances/{id}/timeline
```

The exact API design can change if a simpler approach is better.

---

# 50. ERROR HANDLING

The AI agent must design for:

```text
LLM timeout
LLM malformed JSON
Missing responsibility rule
No eligible officer
Missing evidence
Unsupported file
Duplicate complaint
Transfer rule unavailable
Database failure
```

Fallback:

```text
AI failure
   ↓
Do not silently invent
   ↓
Flag for manual verification
```

Never fabricate government responsibility or officer identity.

---

# 51. DEMO DATA

Create 5–10 complaints, but make 3 especially strong.

### Complaint A — Road + Telecom

Main demo.

### Complaint B — Repeated water complaint

Shows severity escalation.

### Complaint C — Fake PDF closure

Shows evidence verification.

Optional:

### Complaint D — Sensitive complaint

Shows privacy mode.

### Complaint E — Disputed closure

Shows HITL.

---

# 52. SEED DATA SHOULD FEEL REAL

Use:

```text
Realistic organisation names
Realistic department hierarchy
Realistic role/designation names
Synthetic officer names
Synthetic case IDs
Synthetic phone/email
Synthetic complaint history
```

Add:

```text
source = "DEMO_SYNTHETIC"
```

where appropriate.

---

# 53. DO NOT CLAIM THESE ARE REAL GOVERNMENT ASSIGNMENTS

The prototype can say:

> "Based on the prototype responsibility registry..."

rather than:

> "The law says Officer X is legally responsible..."

Unless an authoritative source has actually been verified.

This is especially important for the responsibility rules.

---

# 54. PRODUCT LANGUAGE

Prefer:

> **AI-assisted grievance routing**

> **Evidence-based resolution verification**

> **Transfer accountability**

> **Transparent SLA enforcement**

> **Privacy-shielded grievance submission**

> **Human-in-the-loop review**

Avoid exaggerated claims such as:

> "AI legally determines responsibility."

> "AI guarantees government accountability."

> "AI replaces grievance officers."

The system is an **accountability and decision-support layer**.

---

# 55. DESIGN LANGUAGE

The UI should feel:

```text
Government-grade
Trustworthy
Calm
Clear
Accessible
Transparent
Modern
```

Avoid:

```text
Cyberpunk
Overly futuristic
AI gimmicks
Huge 3D animations
Excessive gradients
Chatbot-first design
```

The AI should feel like infrastructure, not a gimmick.

---

# 56. SUCCESS CRITERIA

The PoC succeeds if a judge can understand within 30–60 seconds:

### Old model

```text
Complaint
↓
Department
↓
Status
↓
Closed
```

### Our model

```text
Complaint
↓
Correct owner
↓
Named responsible role
↓
Deadline
↓
Evidence requirement
↓
AI verification
↓
Transfer protection
↓
Escalation
↓
Citizen dispute
```

The judge should think:

> **"This doesn't just track complaints. It makes the government response accountable."**

---

# 57. THE ONE-LINE PITCH

Primary:

> **"We don't just track whether a grievance is closed — we verify who was responsible, whether they acted on time, and whether their evidence actually proves the problem was solved."**

Alternative:

> **"We redesign grievance redressal around accountability, not status updates."**

---

# 58. FINAL INSTRUCTION TO THE CODING AI

When implementing this project:

1. **Prioritize the citizen experience.**
2. Build a complete, demonstrable vertical slice before adding breadth.
3. Use FastAPI + LangGraph because the developer already knows them.
4. Use SQLite + SQLAlchemy for the PoC.
5. Use Next.js + Tailwind + shadcn/ui for the frontend.
6. Use OpenAI for focused AI tasks.
7. Keep deterministic business rules in application code.
8. Keep AI outputs structured and validated.
9. Never hallucinate government organisations, responsibility, or officers.
10. Use official organisation data where practical and Faker for individual demo data.
11. Make the responsibility registry explicit and auditable.
12. Make the SLA and severity engines deterministic.
13. Make evidence verification visible.
14. Make transfer blocking visible.
15. Make the audit timeline visible.
16. Make Sensitive Mode visible.
17. Keep HITL simple but demonstrable.
18. Do not over-engineer infrastructure.
19. Do not spend the 2-day window building a perfect scraper.
20. Optimize the final product for a **2-minute demo and live public URL**.

## Most important:

> **Build one excellent end-to-end grievance journey rather than ten half-finished features.**

The core demo should be:

```text
Citizen complaint
      ↓
AI understands
      ↓
Correct owner identified
      ↓
Severity increases from repeated complaints
      ↓
Officer + supervisor assigned
      ↓
SLA starts
      ↓
Wrong transfer attempted
      ↓
Transfer blocked
      ↓
Fake/irrelevant evidence uploaded
      ↓
Evidence rejected
      ↓
Real evidence uploaded
      ↓
Evidence verified
      ↓
Complaint resolved
      ↓
Citizen sees exactly WHY
```

That journey is the product.
