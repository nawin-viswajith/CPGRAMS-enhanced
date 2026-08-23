# CPGRAMS AI — Government Organisation & Grievance Responsibility Data Model

## Purpose

For the prototype, use **real government organisational structure and role/designation patterns**, but use **Faker-generated individual names and contact details**.

The model should separate three things:

1. **Who exists?** — Government Organisation Registry
2. **Who is responsible for this issue?** — Responsibility Registry
3. **Who must act on this case now?** — Assignment Engine

---

## 1. Primary Source: IGOD

Use the **Integrated Government Online Directory (IGOD)** as the primary seed for government organisation hierarchy.

IGOD is the official Government of India directory maintained by NIC. It covers Ministries, Departments, Attached/Subordinate Offices, Commissions, Statutory/Autonomous Bodies, Divisions/Units/Wings, Regional/Field Offices and other government organisation categories.

Useful official sources:

- IGOD: https://igod.gov.in/
- Union Ministries: https://igod.gov.in/ug/E002/organizations
- Union Departments: https://igod.gov.in/ug/E003/organizations
- Organisation categories: https://igod.gov.in/categories

IGOD currently lists **53 Union Ministries** and **50 Union Departments**.

### Important distinction

IGOD answers:

> **What government organisations exist and how are they structured?**

It does not by itself provide a complete legal responsibility matrix for every grievance type.

That second layer should be maintained separately.

---

## 2. CPGRAMS Nodal Officer Source

CPGRAMS provides a **List of Nodal Public Grievance Officers**, with fields such as:

- Ministry / Department / Organisation
- Officer name
- Designation
- Address
- Phone
- Email

Official source:

https://www.pgportal.gov.in/Home/NodalPgOfficers

There is also a State/UT nodal officer directory:

https://www.pgportal.gov.in/Home/NodalPgOfficersState

For the prototype, use the **real designations and organisational relationships**, but replace personal names and contact information with Faker-generated values.

Example:

```text
Organisation:
Ministry of Finance

Role:
NODAL_GRIEVANCE_OFFICER

Designation:
Deputy Secretary (Public Grievances)

Mock Name:
Rajiv Sharma

Mock Email:
rajiv.sharma@example.gov.in

Mock Phone:
+91-XXXXXXXXXX
```

---

# 3. Organisation Graph

Do not store the government structure as a flat Ministry → Department list.

Use a parent/child organisation graph.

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
└── Other Government Organisations
```

Every organisation should have a `parent_organization_id`.

This allows:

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

and:

```text
Complaint
  ↓
Responsible Organisation
  ↓
Responsible Team
  ↓
Grievance Officer
  ↓
Supervisor
```

---

# 4. `organizations`

Recommended fields:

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

### `organization_type`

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

### `level`

```text
UNION
MINISTRY
DEPARTMENT
ORGANISATION
DIVISION
REGIONAL
FIELD
STATE
DISTRICT
LOCAL
```

Do not assume every ministry has the same depth. The schema should support variable-depth hierarchies.

---

# 5. Officers and Staff

Use a separate officer table.

## `officers`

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

Example:

```text
id:
OFF-000123

name:
Anil Kumar

designation:
Deputy Secretary (Public Grievances)

role_type:
GRIEVANCE_OFFICER

organization_id:
ORG-00981

reports_to_officer_id:
OFF-000041

jurisdiction:
Assigned Department
```

The name, employee code, email and phone can all be synthetic.

---

# 6. Role Types

Keep **role_type** separate from **designation** because designations differ between organisations.

Recommended role types:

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

System/AI roles should be separate:

```text
AI_ROUTER
AI_EVIDENCE_VERIFIER
AI_TRANSFER_VERIFIER
HITL_REVIEWER
SYSTEM_ADMIN
```

### Important

Never assume:

```text
Designation = Responsibility
```

Instead:

```text
designation:
Deputy Secretary

role_type:
GRIEVANCE_OFFICER
```

Another organisation might have:

```text
designation:
Director

role_type:
NODAL_GRIEVANCE_OFFICER
```

---

# 7. Team Model

Create a team layer between organisation and officers.

## `teams`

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
│
└── Roads Division
      │
      ├── Road Maintenance Team A
      │      ├── Field Officer
      │      └── Action Team Members
      │
      └── Road Maintenance Team B
```

This makes assignment more realistic.

---

# 8. Responsibility Registry

This is the most important table for AI routing.

IGOD tells us **who exists**.

The Responsibility Registry tells us:

> **Who should handle a particular type of grievance?**

## `responsibility_rules`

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

### Responsibility types

```text
PRIMARY
SECONDARY
SUPPORTING
JOINT
ESCALATION
REGULATORY
ADVISORY
```

Example:

```text
Issue:
Road damaged after telecom cable installation

Primary:
Municipal Corporation / Road-owning authority

Supporting:
Telecom Provider

Possible joint responsibility:
Depends on jurisdiction and underlying work order
```

The AI should therefore avoid automatically saying:

> Transfer to Telecom.

Instead:

> Municipal Corporation remains the primary owner; Telecom Provider is a supporting dependency.

---

# 9. Jurisdiction Model

Responsibility may depend on geography.

## `jurisdictions`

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

Example:

```text
India
└── Tamil Nadu
    └── Chennai
        └── Zone
            └── Local Road Division
```

Routing becomes:

```text
Complaint location
       ↓
Jurisdiction
       ↓
Responsible organisation
       ↓
Responsible team
       ↓
Officer
```

---

# 10. Grievance Assignment

## `grievance_assignments`

```text
id
grievance_id
organization_id
team_id
assigned_officer_id
supervisor_officer_id
assignment_type
assigned_by
assigned_at
accepted_at
deadline_at
status
reason
```

### `assignment_type`

```text
PRIMARY
SECONDARY
DEPENDENCY
ESCALATION
REVIEW
HITL
```

Every complaint should ideally have:

```text
Primary Owner
+
Supporting Organisations
+
Grievance Officer
+
Supervisor
+
Action Team
```

---

# 11. Officer Workload

Add workload information so assignment is not random.

## `officer_workload`

```text
officer_id
open_cases
critical_cases
overdue_cases
average_resolution_hours
last_assigned_at
current_capacity
availability_status
```

Example:

```text
Officer A
Open: 18
Overdue: 0

Officer B
Open: 31
Overdue: 7

Officer C
Open: 11
Overdue: 0

→ Assign Officer C
```

For the hackathon, this can be simulated.

---

# 12. Faker Strategy

Use:

**Realistic government structure + realistic designation + synthetic person.**

Example:

```text
Name:
Priya Menon

Designation:
Deputy Secretary (Public Grievances)

Role:
GRIEVANCE_OFFICER

Organisation:
Department of Revenue

Reports To:
Joint Secretary (Public Grievances)

Employee Code:
SYN-GOV-00421
```

Another:

```text
Name:
Vikram Rao

Designation:
Section Officer

Role:
CASE_OFFICER

Organisation:
Regional Field Office

Reports To:
Deputy Director
```

### Always mark demo data

Use:

```text
DEMO / SYNTHETIC DATA
```

Do not make fake officers look like real named government officials.

---

# 13. How to Fetch Government Organisation Data

## Option A — Manual seed

Best for the first hackathon version.

Use the relevant IGOD pages to create a JSON/CSV seed:

```json
{
  "id": "ORG-MOF",
  "name": "Ministry of Finance",
  "type": "MINISTRY",
  "source": "IGOD",
  "source_url": "https://igod.gov.in/"
}
```

Then add its child departments.

Advantages:

- Fast
- Stable
- Easy to control
- No live scraper dependency

---

## Option B — Programmatic ingestion

For a larger prototype:

```text
IGOD
 ↓
Fetch organisation pages
 ↓
Parse organisation name
 ↓
Parse organisation type
 ↓
Parse parent organisation
 ↓
Parse child organisations
 ↓
Store source URL
 ↓
Store last_verified timestamp
```

Run periodically rather than on every complaint.

Recommended:

```text
weekly / monthly ingestion
```

depending on the prototype's requirements.

---

## Option C — Hybrid approach (recommended)

```text
Official Government Sources
          ↓
Periodic ingestion
          ↓
Normalised Government Registry
          ↓
Responsibility Rules
          ↓
AI retrieval
```

Do **not** make the AI browse government websites every time a complaint arrives.

Instead:

```text
Government websites
        ↓
Data ingestion pipeline
        ↓
Validated database
        ↓
AI routing
```

This is faster, cheaper, auditable and much easier to demo.

---

# 14. Source Tracking

Every organisation and responsibility record should retain provenance.

Example:

```text
source_type:
OFFICIAL_DIRECTORY

source_name:
IGOD

source_url:
https://igod.gov.in/

last_verified:
2026-08-23

effective_from:
2026-08-01

confidence:
1.0
```

For responsibility rules:

```text
source_type:
OFFICIAL_GUIDELINE

source_name:
Relevant Government Department

source_url:
...

last_verified:
...

confidence:
0.95
```

This lets the AI explain why a routing decision was made.

---

# 15. AI Must Retrieve, Not Invent

The routing agent should never invent:

```text
Ministry = X
Officer = Y
```

from model knowledge alone.

Use:

```text
Complaint
    ↓
AI extracts intent/entities
    ↓
Search Responsibility Registry
    ↓
Retrieve candidate organisations
    ↓
Validate jurisdiction
    ↓
Retrieve eligible officers
    ↓
Assign
```

If there is no sufficiently confident responsibility match:

```text
NO CONFIDENT MATCH
        ↓
Secondary verification
        ↓
Human / verification workflow
```

---

# 16. Multi-Department Complaints

For complaints involving multiple organisations:

```text
AI detects multiple entities
        ↓
Responsibility Registry
        ↓
Primary + Supporting organisations
        ↓
Create linked sub-tickets
        ↓
One primary owner
        ↓
Dependencies tracked separately
```

Example:

```text
Parent Ticket
CPG-2026-001

Primary:
Municipal Corporation

Dependency:
Telecom Provider

Dependency:
Traffic Police

Primary SLA:
48 hours
```

The citizen sees one complaint while the system manages multiple internal responsibilities.

---

# 17. Transfer Validation

Before an organisation transfers a ticket:

```text
Transfer requested
       ↓
Transfer Gate
       ↓
Check responsibility registry
       ↓
Check jurisdiction
       ↓
Check transfer reason
       ↓
Check required evidence
       ↓
AI validation
       ↓
APPROVE / BLOCK
```

Repeated transfers can trigger escalation:

```text
Transfer #1 → Normal
Transfer #2 → Warning
Transfer #3 → Verification Agent
Transfer #4 → Automatic escalation
```

Make these thresholds configurable.

---

# 18. Minimum Prototype Database

Recommended core tables:

```text
organizations
teams
officers
jurisdictions
responsibility_rules
grievances
grievance_assignments
officer_workload
transfer_requests
transfer_checklists
evidence_documents
resolution_reviews
audit_events
```

Optional later:

```text
organization_contacts
government_documents
sla_rules
severity_rules
dependency_links
appeals
citizen_privacy_preferences
```

---

# 19. Example End-to-End Record

```text
GRIEVANCE
---------
id:
CPG-2026-00124

category:
Road Damage

location:
Chennai / Zone 10

severity:
87

sla:
48 hours

primary_organisation:
Municipal Corporation

primary_team:
Road Maintenance Division

grievance_officer:
OFF-00421

supervisor:
OFF-00112

supporting_organisation:
Telecom Provider

status:
ACTION_PENDING
```

Officer:

```text
OFF-00421

Name:
Faker-generated

Designation:
Realistic government designation

Role:
GRIEVANCE_OFFICER

Reports To:
OFF-00112
```

Supervisor:

```text
OFF-00112

Name:
Faker-generated

Designation:
Realistic senior supervisory designation

Role:
SUPERVISORY_OFFICER
```

---

# 20. Overall Architecture

```text
                    OFFICIAL SOURCES
                         │
          ┌──────────────┴──────────────┐
          │                             │
        IGOD                       CPGRAMS
          │                             │
          │                   Nodal Officer data
          │                             │
          └──────────────┬──────────────┘
                         ▼
              GOVERNMENT REGISTRY
                         │
        ┌────────────────┼────────────────┐
        │                │                │
 Organizations    Responsibility      Officers
     Graph             Rules            / Teams
        │                │                │
        └────────────────┼────────────────┘
                         ▼
                AI ROUTING ENGINE
                         │
                         ▼
                    GRIEVANCE
                         │
              ┌──────────┴──────────┐
              │                     │
        Primary Owner          Dependencies
              │                     │
        Grievance Officer      Supporting Teams
              │
          Supervisor
              │
         Action Team
```

---

# 21. Final Design Principle

Keep these three questions separate:

```text
QUESTION 1
Who exists?

→ Government Organisation Registry
→ IGOD
```

```text
QUESTION 2
Who is responsible for this issue?

→ Responsibility Registry
→ Government rules / official documents
```

```text
QUESTION 3
Who should handle this case right now?

→ Assignment Engine
→ Organisation
→ Jurisdiction
→ Team
→ Grievance Officer
→ Supervisor
→ Workload
```

Therefore:

> **IGOD tells us who exists.**

> **Responsibility rules tell us who owns the problem.**

> **The assignment engine tells us who must act.**

> **The SLA engine tells us by when.**

> **The evidence verifier tells us whether the action is real.**

> **The escalation engine ensures the case cannot disappear.**
