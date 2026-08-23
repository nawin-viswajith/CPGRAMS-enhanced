**# CPGRAMS AI — Smart Citizen Grievance Assistant**

**## 1. Executive Summary**

CPGRAMS (Centralised Public Grievance Redress and Monitoring System) is designed to route citizen grievances to the appropriate government authorities. However, the current experience places much of the burden of understanding government bureaucracy on the citizen.

CPGRAMS AI introduces a multilingual, AI-powered citizen interface that allows people to describe their problem naturally through text or voice. The system interprets the grievance, identifies the relevant government department, extracts important information, detects missing documents or details, and converts the complaint into a structured grievance.

The solution also introduces transparent grievance tracking and citizen-controlled escalation, reducing the risk of unresolved complaints being prematurely closed.

Product promise: Tell us what went wrong. We'll figure out where it belongs, what's needed, and what happens next.

**## 2. Problem**

Citizens face three major problems when using grievance-redressal systems.

**### 2.1 Categorization Fatigue and Department Blindness**

Citizens are expected to navigate rigid hierarchies such as:

\`Ministry → Department → Main Category → Sub-Category\`

Most citizens do not know which government organization owns their problem.

For example, an incorrect Provident Fund record could involve the Ministry of Labour & Employment, EPFO, a regional office, or a specific field office. Requiring citizens to understand this hierarchy creates unnecessary friction.

**### 2.2 Closed Without Resolution**

A grievance can be marked as closed with a generic administrative response such as:

"Please approach the field office."

or

"Action initiated under local procedures."

The ticket may technically be closed even though the citizen's underlying problem remains unresolved.

Once a grievance is closed, the citizen may have to start the process again rather than continuing the existing case or disputing the resolution.

**### 2.3 Limited Status Transparency**

Broad statuses such as:

\- Under Process

\- Forwarded to Sub-Officer

\- Pending

\- Closed

do not tell the citizen enough about what is actually happening.

Citizens need to know:

\- Who currently owns the grievance

\- What action has been taken

\- Whether additional information is required

\- What is blocking resolution

\- What the next action will be

\- When a response is expected

\- Whether escalation is available

**## 3. Real-World Scenario: Unresolved Provident Fund Claim**

Consider a citizen whose former employer entered an incorrect Date of Exit (DOE) on their EPFO record, preventing a Provident Fund withdrawal.

**### Current Journey**

**#### Step 1 — Filing**

The citizen encounters a hierarchy such as:

Ministry → Ministry of Labour & Employment → Field Office → EPFO → Sub-Office → Category

Unable to determine the correct classification, the citizen selects a generic grievance category.

**#### Step 2 — Delayed Routing**

The grievance is routed to an administrator before being manually transferred to the relevant regional or field office.

The citizen sees only:

Forwarded to Nodal Officer

There is little visibility into ownership or the reason for the delay.

**#### Step 3 — Closure**

After a period of inactivity, the citizen receives a disposal notification.

The officer's response may instruct the citizen to approach a local office or submit additional documentation.

The grievance is marked:

Closed

Yet the underlying PF problem remains unresolved.

**#### Step 4 — Repetition**

The citizen must potentially:

\- File another grievance

\- Re-enter the same information

\- Re-upload documents

\- Wait for routing again

\- Repeat the process

This creates a frustrating grievance loop.

**## 4. Proposed Solution**

**### CPGRAMS AI**

CPGRAMS AI acts as an intelligent citizen-facing layer over the existing grievance process.

Instead of asking citizens to understand government taxonomy, the system allows them to explain their problem naturally.

**#### Proposed Journey**

\`\`\`text

┌─────────────────────────────────────────────────────────────┐

│              MULTILINGUAL VOICE / TEXT INTAKE               │

│                                                             │

│ "My PF withdrawal was rejected because my previous          │

│  company entered the wrong exit date."                      │

│                                                             │

│        Speak in Hindi / Tamil / English / Telugu             │

└──────────────────────────────┬──────────────────────────────┘

                               │

                               ▼

┌─────────────────────────────────────────────────────────────┐

│                    AI SMART INTENT ENGINE                    │

│                                                             │

│ Ministry:        Labour & Employment                        │

│ Department:      EPFO                                       │

│ Office:          Relevant Field Office                      │

│ Category:        Incorrect Date of Exit (DOE)               │

│ Entities:        UAN / Employer / PF Claim                  │

│ Missing Data:    UAN Number                                 │

└──────────────────────────────┬──────────────────────────────┘

                               │

                               ▼

┌─────────────────────────────────────────────────────────────┐

│                    CITIZEN DASHBOARD                        │

│                                                             │

│ Submitted → Assigned → Document Audit → Resolution           │

│                                                             │

│ SLA: 12 days remaining                                      │

│ Current Owner: Officer X                                    │

│                                                             │

│ [ Accept Resolution ]   [ Dispute & Escalate ]              │

└─────────────────────────────────────────────────────────────┘

\`\`\`

**## 5. Round 1 MVP**

With limited development time, the MVP should focus on one high-impact capability:

**\*\*AI-Powered Smart Intent Multilingual Voice/Text Intake\*\***

The system should demonstrate that a citizen can describe a government problem naturally and have AI transform it into a correctly structured grievance.

**### Example Input**

"My previous company entered the wrong exit date on EPFO and my PF claim is blocked."

**### AI Output**

\- **\*\*Ministry:\*\*** Ministry of Labour & Employment

\- **\*\*Department:\*\*** EPFO

\- **\*\*Office:\*\*** Relevant Field Office

\- **\*\*Category:\*\*** Incorrect Date of Exit (DOE)

\- **\*\*Entities Detected:\*\***

   - Former Employer

   - PF Claim

   - Date of Exit

\- **\*\*Missing Information:\*\*** UAN Number



The citizen does not need to understand the government's internal organizational structure.

**## 6. Core Product Features**

**### 6.1 Smart Intent — Natural Language and Voice Intake**

The citizen sees a single conversational input:

Explain your issue in plain language or record your voice.

The PoC can support:

\- English

\- Hindi

\- Tamil

\- Telugu

The AI should:

The AI should:

\- Convert speech to text.

\- Detect the language.

\- Identify the grievance intent.

\- Extract relevant entities.

\- Identify the likely ministry.

\- Identify the department or sub-department.

\- Map the grievance to a category.

\- Detect missing information.

\- Identify potentially required documents.

\- Generate a structured grievance summary.

**#### Structured Output**

\`\`\`json

{

  "intent": "submit\_grievance",

  "ministry": "Ministry of Labour & Employment",

  "department": "EPFO",

  "office": "Relevant Field Office",

  "category": "Incorrect Date of Exit",

  "entities": [

    "PF withdrawal",

    "Date of Exit",

    "Former employer"

  ],

  "missing\_information": [

    "UAN"

  ]

}

\`\`\`



The AI should also validate whether enough information is available before submission.

For example:

"I can route this grievance to EPFO. I still need your UAN number to continue."

**## 7. Transparent Grievance Tracker**

Replace vague status labels with a visual timeline.

**### Proposed Experience**

\`\`\`text

✓ Submitted

      ↓

✓ Assigned to Officer X

      Gurugram Field Office

      ↓

✓ Document Audit

      ↓

● Resolution Pending

      ↓

○ Citizen Confirmation

\`\`\`

**### Information Displayed**

The citizen should be able to see:

\- Current owner

\- Current stage

\- Completed actions

\- Pending documents

\- Next expected action

\- SLA countdown

\- Escalation eligibility

**### Example**

**\*\*GRIEVANCE #MORLY/E/2026/00123\*\***

Current Stage

Resolution Pending

Assigned To

Officer X

EPFO — Gurugram

SLA

12 days remaining

Next Action

Verification of Date of Exit correction

Documents

✓ UAN

✓ Employment proof

⚠ Joint Declaration required



For the hackathon, this tracker can use simulated data.

**## 8. Citizen-Controlled Resolution and Escalation**

When an officer marks a grievance as resolved, the citizen should be given an opportunity to confirm whether the problem was actually resolved.

**### Resolution Received**

Was your problem actually resolved?

[ Accept Resolution ]

[ Dispute & Escalate ]



If the citizen disputes the resolution:

\- The grievance remains in the escalation workflow.

\- The officer's response is preserved.

\- The citizen's reason for disputing the resolution is captured.

\- The case is forwarded to the appropriate higher authority.

\- The citizen does not need to create an entirely new grievance.

For the PoC, this can be represented through a simulated escalation workflow.

**## 9. System Architecture**

\`\`\`text

                         ┌──────────────────────────────┐

                         │         CITIZEN UI           │

                         │ React Web + Voice Interface │

                         └──────────────┬───────────────┘

                                        │

                                        ▼

┌─────────────────────────────────────────────────────────────────┐

│ LAYER 1 — GATEWAY / ROUTER SUPERVISOR                           │

│                                                                 │

│ • Speech-to-Text                                                │

│ • Language Detection                                            │

│ • Intent Classification                                         │

│                                                                 │

│ Intent → Submit Grievance / Check Status / General Inquiry      │

└───────────────┬─────────────────┬────────────────┬──────────────┘

                │                 │                │

                ▼                 ▼                ▼

┌───────────────────────┐ ┌────────────────────┐ ┌────────────────────┐

│ 2A — INTAKE AGENT    │ │ 2B — STATUS AGENT  │ │ 2C — SUPPORT AGENT │

│                       │ │                    │ │                    │

│ • Entity extraction   │ │ • Ticket lookup    │ │ • Policy Q&A       │

│ • Missing data check  │ │ • Lifecycle audit  │ │ • RAG search       │

│ • Taxonomy mapping    │ │ • Remark analysis  │ │ • Appeal guidance  │

│ • Document inspector  │ │ • Escalation       │ │ • Procedure help   │

└───────────┬───────────┘ └──────────┬─────────┘ └──────────┬─────────┘

            │                        │                      │

            └────────────────────────┼──────────────────────┘

                                     │

                                     ▼

┌─────────────────────────────────────────────────────────────────┐

│ LAYER 3 — TOOL BUS                                              │

│                                                                 │

│ CPGRAMS Data                                                    │

│ → Tickets / officers / timelines                                │

│                                                                 │

│ Government Taxonomy                                             │

│ → Ministry / Department / Category                              │

│                                                                 │

│ Government Documents                                            │

│ → Guidelines / FAQs / procedures                                │

└───────────────────────────────┬─────────────────────────────────┘

                                │

                                ▼

┌─────────────────────────────────────────────────────────────────┐

│ LAYER 4 — DATA & STATE                                          │

│                                                                 │

│ PostgreSQL / SQLite                                             │

│ → Tickets / Officers / Timelines                                │

│                                                                 │

│ Qdrant / Pinecone                                               │

│ → Government documents / FAQs                                   │

└─────────────────────────────────────────────────────────────────┘

\`\`\`

**## 10. Agent Responsibilities**

**### 10.1 Router Supervisor**

The supervisor determines which workflow should handle the citizen's request.

Responsibilities:

\- Speech-to-text

\- Language detection

\- Intent classification

\- Conversation routing

Example:

User:

"My PF claim is stuck because my employer entered the wrong exit date."

Router:

→ Submit Grievance

→ Route to Intake Agent

**### 10.2 Intake and Categorization Agent**

The Intake Agent converts an unstructured complaint into structured government metadata.

Responsibilities:

\- Entity extraction

\- Ministry mapping

\- Department mapping

\- Category classification

\- Missing-data detection

\- Document requirement detection

\- Structured grievance generation

The agent should perform a validation step:

Do I have enough information to submit this grievance?

If not, it should request only the missing information necessary to proceed.

**### 10.3 Status and Audit Agent**

The Status Agent handles existing grievances.

Responsibilities:

\- Retrieve ticket lifecycle

\- Identify current owner

\- Analyze officer remarks

\- Detect prolonged inactivity

\- Identify potential non-resolution

\- Determine escalation eligibility

Example:

Status:

Closed

Officer Remark:

"Please contact the field office."

AI Analysis:

Potential non-resolution detected.

Citizen Action:

[ Dispute & Escalate ]

**### 10.4 Support and Advisory Agent**

The Support Agent answers procedural questions using verified government documentation.

Examples include:

\- Appeal procedures

\- Required documents

\- Government service procedures

\- Department responsibilities

Responses should be grounded in retrieved government documentation rather than generated from unsupported model knowledge.

**## 11. Tool Layer**

Agents can interact with mock government services through structured tools.

**#### CPGRAMS Data**

\`\`\`text

submit\_ticket()

get\_ticket\_status()

get\_ticket\_timeline()

get\_officer()

update\_ticket()

escalate\_ticket()

\`\`\`

**#### Government Taxonomy**

\`\`\`text

lookup\_ministry()

lookup\_department()

lookup\_category()

validate\_taxonomy()

\`\`\`

**#### Government Documents**

\`\`\`text

search\_government\_docs()

query\_policy()

find\_appeal\_procedure()

find\_required\_documents()

\`\`\`



For the hackathon PoC, these tools can operate entirely against mock data.

**## 12. Guardrails and Privacy**

Because grievance submissions can contain sensitive personal information, privacy and model safety should be built into the architecture from the beginning.

**### 12.1 Topic Guardrails**

The system should identify requests that fall outside the supported grievance workflow and avoid presenting unsupported guidance.

Examples of potentially out-of-scope matters include:

\- RTI matters

\- Court or sub-judice matters

\- Other categories excluded by the relevant grievance rules

The system should respond with a clear explanation and direct the citizen toward the appropriate official channel rather than attempting to process the request incorrectly.

**### 12.2 Prompt Injection Protection**

User input should never be treated as trusted system instructions.

The architecture should separate:

\- System instructions

\- Government taxonomy

\- Retrieved documents

\- Citizen-provided content

The model should not reveal system prompts, internal instructions, credentials, or hidden implementation details even if a user attempts to manipulate the conversation.

**### 12.3 Grounded Government Information**

When answering procedural questions, the Support Agent should rely on retrieved official documentation.

If the required information cannot be found in the trusted knowledge base, the system should avoid inventing an answer and instead state that it cannot verify the information.

**### 12.4 PII Minimization**

Grievances may contain information such as:

\- Aadhaar numbers

\- UANs

\- PANs

\- Bank details

\- Phone numbers

\- Addresses

\- Employment information

Only information necessary for the specific grievance should be retained and processed.

A privacy layer should detect and protect sensitive identifiers before unnecessary exposure to downstream AI components.

**### 12.5 PII Redaction Architecture**

A privacy-preserving flow can be implemented as:

\`\`\`text

Citizen Input

     │

     ▼

PII Detection / Redaction

     │

     ▼

Masked Citizen Text

     │

     ▼

AI Intent + Categorization

     │

     ▼

Structured Output

     │

     ▼

Secure Local Rehydration

     │

     ▼

Grievance Database

\`\`\`



Example:

Original:

"My Aadhaar is 1234-5678-9012 and my UAN is 100987654321."

Masked:

"My Aadhaar is \<AADHAAR\_1> and my UAN is \<UAN\_1>."



The exact implementation should be chosen based on the final data-flow, hosting environment, and applicable privacy requirements.

**### 12.6 Consent and Transparency**

Before voice recording or processing personal information, the interface should clearly explain:

\- What information is being collected

\- Why it is being collected

\- How it will be used

\- What information is optional

\- How the citizen can proceed

For the PoC, this can be represented through a simple consent gateway.

**## 13. Recommended Technology Stack**

\| Layer | Recommended Technology | Purpose |

\| --- | --- | --- |

\| Frontend | React / Next.js | Citizen interface |

\| UI | Tailwind CSS | Fast, polished visual design |

\| Voice | Multilingual speech model | Speech input |

\| Router | Fast LLM | Intent classification |

\| Reasoning | Strong reasoning LLM | Extraction and categorization |

\| Structured Output | JSON Schema | Reliable metadata |

\| Backend | Node.js / Python | API and orchestration |

\| Database | SQLite / PostgreSQL | Mock grievance state |

\| RAG | Qdrant / Pinecone | Government document retrieval |

\| Tool Layer | MCP | Standardized tool access |

Model selection should remain flexible and be based on current API availability, latency, cost, multilingual performance, and reliability.

**## 14. What to Build in 48 Hours**

The objective is not to rebuild CPGRAMS.

The objective is to demonstrate a significantly better citizen experience.

**### Build**

**#### 1. Smart Intake Screen**

A single-page interface containing:

\`\`\`text

┌──────────────────────────────────────────────────────────┐

│                                                          │

│  Explain your government issue                          │

│                                                          │

│  "My PF withdrawal is blocked because my employer       │

│   entered the wrong exit date."                         │

│                                                          │

│                 🎙 Speak / Record                        │

│                                                          │

└──────────────────────────────────────────────────────────┘

\`\`\`

**#### 2. Live AI Categorization Card**

Display the AI's structured interpretation:

\- ✓ Language: Tamil

\- ✓ Intent: Submit Grievance

\- ✓ Ministry: Labour & Employment

\- ✓ Department: EPFO

\- ✓ Office: Relevant Field Office

\- ✓ Category: Incorrect Date of Exit

\- ⚠ Missing: UAN Number

**#### 3. Grievance Timeline**

Use a realistic mock timeline:

\`\`\`text

✓ Submitted

     ↓

✓ Assigned

     ↓

✓ Document Audit

     ↓

● Resolution Pending

     ↓

○ Citizen Confirmation

\`\`\`

**#### 4. Dispute and Escalate**

Demonstrate a closed-ticket scenario:

Officer Resolution

──────────────────────────────

"Please approach the local field office."

Was your issue resolved?

[ Accept Resolution ]

[ Dispute & Escalate ]



After clicking Dispute & Escalate, visibly update the ticket:

⚠ Resolution disputed

Ticket remains active.

Escalated to:

Higher Appellate Authority

**## 15. What Not to Build**

Avoid spending the limited hackathon time on:

\- Real CPGRAMS API integration

\- Complex authentication

\- Production officer dashboards

\- Complete grievance lifecycle management

\- Real government escalation workflows

\- Multi-page citizen portals

\- Complex database architecture

\- Fully autonomous agents

These features increase engineering complexity without proportionally improving the core demonstration.

**## 16. One-Minute Demo Flow**

**### 0–10 Seconds — Show the Problem**

Show the complexity of traditional categorization:

\`\`\`text

Ministry

   ↓

Department

   ↓

Field Office

   ↓

Sub-Office

   ↓

Category

   ↓

Sub-Category

\`\`\`



Narration:

"Citizens shouldn't need to understand the government's organizational structure to report a problem."

**### 10–25 Seconds — Natural Language Intake**

The citizen says:

"My previous company entered the wrong exit date on EPFO and my PF claim is blocked."

The system immediately produces:

\`\`\`text

Ministry   → Labour & Employment

Department → EPFO

Category   → Incorrect Date of Exit

Entity     → UAN

\`\`\`

**### 25–40 Seconds — Missing Information**

The AI identifies missing information:

"I can route this to EPFO. I just need your UAN number."

This demonstrates that the system is not merely generating text. It is determining what information is required to process the grievance.

**### 40–50 Seconds — Transparent Tracking**

Show:

\`\`\`text

Submitted

   ↓

Assigned to Officer X

   ↓

Document Audit

   ↓

Resolution Pending

\`\`\`

SLA: 12 days remaining

**### 50–60 Seconds — The Payoff**

Simulate an officer response:

"Please approach the local field office."

The citizen clicks:

Dispute & Escalate

The system responds:

⚠ Resolution disputed

Ticket remains active.

Escalated to:

Higher Appellate Authority

Citizen does not need to file a new grievance.

Closing Message

AI shouldn't just help citizens file grievances. It should help them get them resolved.

**## 17. Why This Is the Strongest Round 1 Feature**

**### 17.1 It Attacks the Biggest UX Bottleneck**

The citizen does not need to know:

"Which ministry owns my problem?"

They simply describe what happened.

AI translates:

Citizen Language → Government Taxonomy

**### 17.2 It Demonstrates Genuine AI Usage**

The system uses AI for:

\- Speech recognition

\- Intent detection

\- Entity extraction

\- Classification

\- Taxonomy mapping

\- Missing-information detection

\- Document inspection

\- Structured output generation

**### 17.3 It Creates a Strong Visual Demonstration**

The transformation is immediately understandable:

\`\`\`text

Citizen speaks naturally

          ↓

AI understands

          ↓

Metadata appears

          ↓

Department identified

          ↓

Grievance becomes structured

          ↓

Citizen tracks resolution

\`\`\`

**### 17.4 It Is Achievable Quickly**

The core experience can be demonstrated using:

\- One page

\- One AI endpoint

\- Structured JSON

\- Mock CPGRAMS data

\- Static or simulated timeline

\- Simulated escalation

The goal is to demonstrate the future experience rather than rebuild the entire government infrastructure.

**

## 19. Enhanced Grievance Accountability Layer

The next evolution of CPGRAMS AI is not only to help citizens file and track grievances, but to create an accountable, evidence-driven execution layer that prevents complaints from being ignored, falsely closed, or endlessly transferred.

### 19.1 Intelligent Assignment and Ownership

When a new grievance is registered, the AI determines the relevant ministry, department, sector, jurisdiction, and primary responsible team. The system then assigns:

- Primary responsible team
- Grievance Officer
- Sector Supervisor
- Assignment timestamp
- Expected first-action deadline
- Resolution SLA

Each grievance therefore has an explicit ownership contract rather than an ambiguous "forwarded" state.

Example:

```text
Complaint #CPG-10234

Primary Department: Municipal Corporation
Primary Team: Roads Division
Grievance Officer: Officer A
Supervisor: Officer B

Ownership accepted: YES
Assigned: 23 Aug 2026
Expected first action: 25 Aug 2026
Resolution SLA: 12 days
```

### 19.2 100-Point Severity and SLA Engine

Repeated grievances should increase priority when they indicate a persistent or systemic problem. The system evaluates signals such as:

| Signal | Example Weight |
| --- | ---: |
| Same unique user repeats complaint | +10 |
| Multiple citizens report the same issue | +20 |
| Same geographic area | +15 |
| Same issue/category | +15 |
| Repeated within a defined period | +10 |
| Previous unresolved grievance | +15 |
| High-impact or sensitive category | +10 |
| Previous SLA violation | +15 |

The score is configurable and may exceed 100 for systemic grievances.

```text
0–20     → Normal
21–40    → Moderate
41–60    → High
61–80    → Critical
81–100   → Priority
100+     → Systemic / Mass Grievance
```

The AI identifies patterns and produces structured signals. A deterministic rules engine calculates the final score, while a configurable SLA engine converts the score into an action deadline.

Example:

```text
17 unique complainants
Same locality
Same road issue
Reported within 9 days

Severity = 87/100
Priority = Critical
Action deadline = 48 hours
```

The LLM should not independently decide the final SLA. AI provides evidence and signals; policy rules determine the enforceable deadline.

### 19.3 Automatic SLA Escalation

If the responsible team does not update the grievance within the assigned period:

```text
Team misses deadline
        ↓
System records SLA violation
        ↓
Assigned Grievance Officer notified
        ↓
Follow-up deadline generated
        ↓
Supervisor visibility increases
        ↓
Repeated failure → escalation workflow
```

Every SLA event is recorded in the grievance audit trail.

---

## 20. AI Resolution Verifier

A grievance must not become resolved merely because an officer uploaded a document.

Before a resolution can be accepted, the AI Resolution Verifier compares:

- Original citizen complaint
- Officer's claimed action
- Uploaded evidence
- Relevant location/context
- Required proof defined by policy
- Previous grievance history

### Resolution Workflow

```text
Officer wants to mark RESOLVED
            ↓
Upload proof
            ↓
AI Resolution Verifier
            ↓
       ┌────┴────┐
       │         │
     PASS      FAIL
       │         │
       ↓         ↓
Resolution   Case remains OPEN
eligible         ↓
             Reason shown
                 ↓
             Resubmission
```

The verifier should detect generic, blank, irrelevant, duplicated, or non-responsive evidence where technically feasible.

Example:

```text
Citizen complaint:
"Streetlight outside Government School has been non-functional for 3 months."

Officer evidence:
"Action initiated as per procedure."

AI finding:

❌ INSUFFICIENT EVIDENCE

Required:
✓ Streetlight-specific action
✓ Location-specific evidence
✓ Evidence of repair/replacement

Submitted:
Generic administrative response

Resolution NOT approved.
```

The AI should never approve an empty attachment simply because a file exists.

---

## 21. Human-in-the-Loop Resolution Validation

AI should assist with evidence validation but should not become the final authority in contested cases.

If proper evidence is submitted but the AI rejects it, or if the case reaches a configured dispute threshold, Human-in-the-Loop review is activated.

```text
Evidence submitted
        ↓
AI validation
        ↓
 ┌──────┴──────┐
 PASS          FAIL
  │              │
  ↓              ↓
Resolution    Resubmit
eligible          │
                  ↓
           Repeated disagreement
                  ↓
               HITL
                  ↓
       2 independent officers
                  ↓
          APPROVE / REJECT
```

Every human review must record:

- Reviewer identity
- Evidence reviewed
- AI recommendation
- Policy/rules considered
- Human decision
- Reason for override, if applicable
- Timestamp

AI must not silently override an authorized human decision.

---

## 22. Multi-Department Responsibility Resolver

Some grievances genuinely involve multiple agencies. The objective is not to prevent legitimate collaboration, but to prevent ownership ping-pong.

The system maintains a Responsibility Registry / Knowledge Graph containing known relationships between:

- Issue types
- Geography
- Government departments
- Agencies
- Contractors or service providers where appropriate
- Primary responsibilities
- Supporting responsibilities
- Dependency relationships

Example:

```text
Issue:
Road excavation for telecom cable

Road restoration
       ↓
Municipal Corporation

Cable relocation
       ↓
Telecom Provider

Traffic management
       ↓
Traffic Police

Primary Owner:
Municipal Corporation

Supporting Agencies:
Telecom Provider
Traffic Police
```

Instead of transferring the entire grievance back and forth, the system creates one primary owner and synchronized dependency/sub-tickets for supporting agencies.

```text
                 PRIMARY TICKET
                 Municipal Corp.
                       │
              ┌────────┴────────┐
              ↓                 ↓
       Dependency Ticket   Dependency Ticket
       Telecom Provider    Traffic Police
```

The citizen continues to see one coherent grievance journey.

### 22.1 Responsibility Lookup

During the first AI assignment, the system checks the responsibility database before assigning or transferring ownership.

If no reliable responsibility record exists:

1. AI identifies the likely authorities.
2. The system searches trusted government responsibility data.
3. Where necessary, an authorized verification workflow is triggered.
4. The assignment remains auditable until responsibility is established.

---

## 23. AI-Assisted Transfer Gate

A ministry or department cannot repeatedly transfer a grievance without accountability.

Before a transfer is permitted, the responsible team completes a predefined checklist.

```text
Transfer Request

☑ Jurisdiction verified
☑ Responsible department identified
☑ Reason for transfer provided
☑ Supporting evidence attached
☑ Responsibility registry checked
☑ Handoff information completed

[ SUBMIT TRANSFER ]
```

The AI validates the checklist and supporting evidence.

If required information is missing:

```text
TRANSFER BLOCKED

Reason:
Responsibility evidence missing.

Required:
☑ Jurisdiction proof
☑ Department responsibility
☑ Reason for transfer
☐ Supporting document

Please provide the missing evidence.
```

The checklist should be policy-driven and configurable by grievance category.

### 23.1 Repeated Transfer Detection

The system maintains transfer history for every grievance.

```text
Transfer #1
Normal transfer
        ↓
Transfer #2
Repeated ownership dispute detected
        ↓
Transfer #3
Verification Agent activated
        ↓
Transfer history + checklists reviewed
        ↓
Grievance Officer notified
```

After a configurable threshold, such as 2–3 repeated transfers, the Verification Agent generates a transfer dispute report.

Example:

```text
TRANSFER DISPUTE REPORT

Complaint: CPG-10234
Transfer count: 3

Department A → Department B
Reason: Jurisdiction

Department B → Department A
Reason: Responsibility

Department A → Department B
Reason: Missing dependency

AI finding:
Both departments have partial responsibility.

Recommended:
Primary Owner: Department A
Supporting Agency: Department B

Action:
Grievance Officer review required.
```

---

## 24. Privacy-Shielded / Sensitive Grievance Mode

Citizens may be reluctant to report problems involving local authorities, contractors, employers, or service providers if unnecessary personal information is exposed to the responding organization.

The system therefore provides a Privacy-Shielded / Sensitive Mode that minimizes unnecessary identity exposure.

The objective is not to promise absolute anonymity. Authorized authorities may still require identity information for legitimate processing. Instead, the architecture separates citizen identity from operational grievance information and restricts access according to policy.

```text
Citizen Identity Vault
        │
        │ Encrypted / Restricted
        ▼
Privacy Gateway
        │
        ├──► Authorized Identity Access
        │
        └──► Agency receives only
             necessary operational information
```

Unnecessary exposure of the following should be prevented where policy allows:

- Personal phone number
- Personal email
- Full residential address
- Aadhaar/PAN or other sensitive identifiers
- Other information not required for resolution

The system should provide clear consent and transparency about what information is collected, why it is needed, and who may access it.

### 24.1 Sensitive Mode Trigger

For configured grievance categories, the interface can ask:

> Would you like to submit this grievance in Sensitive Mode?

The citizen is shown a clear explanation of what information will be restricted and what information may still be required by authorized personnel.

---

## 25. Citizen Dispute and Escalation 2.0

The existing Accept Resolution / Dispute & Escalate workflow is extended into a formal resolution challenge process.

```text
Officer claims resolution
          ↓
AI evidence verification
          ↓
Evidence approved
          ↓
Citizen notified
          ↓
Citizen disagrees
          ↓
DISPUTE
          ↓
Head of Grievance / Appellate Authority
          ↓
Independent review
          ↓
Checklist + evidence validation
          ↓
Final human decision
```

When a citizen disputes a resolution:

- The original grievance remains available.
- The officer's response is preserved.
- The citizen's reason for disputing is captured.
- Evidence and transfer history are included in the review.
- The case is assigned to the designated higher authority.
- The citizen does not need to create a new grievance.

AI assists by summarizing the case, comparing evidence, identifying contradictions, retrieving applicable rules, and identifying missing information. The authorized human authority makes the final decision.

---

## 26. End-to-End Accountability Architecture

The enhanced architecture extends the original citizen-facing AI layer into an accountability system.

```text
                    CITIZEN
                       │
                Voice / Text
                       │
                       ▼
              ┌─────────────────┐
              │ AI INTAKE LAYER │
              │ Intent + Entity │
              │ Classification  │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │ RESPONSIBILITY  │
              │    ENGINE       │
              │                 │
              │ Taxonomy        │
              │ Jurisdiction    │
              │ Responsibility  │
              │ Dependencies    │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │ SEVERITY ENGINE │
              │   100+ Points   │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │   SLA ENGINE    │
              │ Deadline / Rule │
              └────────┬────────┘
                       │
                       ▼
             PRIMARY OWNER ASSIGNED
                       │
            ┌──────────┴──────────┐
            │                     │
            ▼                     ▼
      ACTION / UPDATE       TRANSFER REQUEST
            │                     │
            ▼                     ▼
     EVIDENCE UPLOAD       TRANSFER GATE
            │                     │
            ▼                     ▼
       AI EVIDENCE          AI VALIDATION
        VERIFIER                  │
            │              ┌──────┴──────┐
          PASS           APPROVE       BLOCK
            │
            ▼
     RESOLUTION PROPOSED
            │
            ▼
       CITIZEN REVIEW
        │          │
      ACCEPT      DISPUTE
        │          │
        │          ▼
        │      HUMAN REVIEW
        │          │
        │      2+ OFFICERS
        │          │
        └──────┬───┘
               ▼
          FINAL OUTCOME
```

A cross-cutting layer provides:

```text
┌────────────────────────────────────────────┐
│ PRIVACY + AUDIT + EXPLAINABILITY LAYER     │
│                                            │
│ PII Protection                             │
│ Access Control                             │
│ Decision Logs                              │
│ Evidence Records                           │
│ Human Overrides                            │
│ Immutable Audit Trail                      │
└────────────────────────────────────────────┘
```

---

## 27. Recommended AI vs Rules vs Human Responsibility

A critical design principle is that AI should not be the sole authority for consequential government decisions.

| Function | AI | Rules Engine | Human |
| --- | --- | --- | --- |
| Intent detection | Primary | Guardrail | Optional |
| Entity extraction | Primary | Validation | Optional |
| Department recommendation | Primary | Validation | Override |
| Responsibility lookup | Assist | Primary | Override |
| Severity signals | Primary | Primary scoring | Override |
| SLA calculation | Input | Primary | Policy owner |
| Transfer validation | Assist | Primary | Escalation |
| Evidence inspection | Primary | Policy validation | HITL |
| Resolution approval | Recommend | Enforce workflow | Final authority where required |
| Disputed closure | Summarize/analyze | Route | Final authority |

This separation makes the system more explainable, auditable, and appropriate for high-impact public-sector workflows.

---

## 28. Strongest End-to-End Demo Scenario

For a hackathon demonstration, the complete system should revolve around one complaint rather than attempting to demonstrate every possible grievance type.

### Example: Repeated Road / Telecom Grievance

A citizen reports:

> "The road in my locality has been repeatedly dug up for telecom cable work and has remained unrepaired for three weeks."

The demo proceeds as follows:

```text
1. AI understands the complaint
        ↓
2. Identifies Municipal Corporation + Telecom dependency
        ↓
3. Responsibility Registry identifies primary owner
        ↓
4. 17 similar complaints are detected
        ↓
5. Severity = 87/100
        ↓
6. SLA = 48 hours
        ↓
7. Municipality attempts transfer
        ↓
8. Transfer Gate requires justification/evidence
        ↓
9. Invalid transfer is blocked
        ↓
10. Municipality submits resolution evidence
        ↓
11. AI Resolution Verifier rejects generic PDF
        ↓
12. Municipality submits proper evidence
        ↓
13. Citizen receives resolution notification
        ↓
14. Citizen disputes resolution
        ↓
15. Head of Grievance + HITL review
        ↓
16. Final accountable decision
```

This single journey demonstrates routing, responsibility, severity, SLA enforcement, evidence validation, transfer prevention, citizen transparency, privacy-aware processing, and human escalation.

---

## 29. What to Build for the Hackathon

The enhanced vision is intentionally larger than the MVP. The prototype should demonstrate the highest-value accountability loop rather than implementing a production government platform.

### Recommended MVP

Build these five capabilities:

1. **Smart multilingual intake**
2. **Responsibility + primary-owner assignment**
3. **100-point severity + configurable SLA simulation**
4. **AI evidence verification**
5. **Transfer Gate + dispute/escalation simulation**

Privacy-Shielded Mode, the Responsibility Registry, HITL review, and the full audit trail can use simulated/mock data for the demonstration.

### Avoid for the 48-hour prototype

- Real CPGRAMS API integration
- Production authentication
- Full government department integrations
- Fully autonomous government decision-making
- Complex production-grade identity infrastructure
- Complete multi-agency workflow implementation
- Large-scale real-time data ingestion

The objective is to demonstrate the future accountability model convincingly, not to rebuild CPGRAMS.

---

## 30. New Product Positioning

### The Problem

Government grievance systems can make citizens responsible for understanding bureaucracy while providing limited visibility into ownership, deadlines, evidence quality, and inter-agency accountability.

### The Solution

CPGRAMS AI adds an intelligent accountability layer that understands grievances, identifies responsible ownership, detects repeated or systemic issues, assigns rule-based urgency, enforces evidence-backed status changes, prevents irresponsible transfers, protects unnecessary exposure of citizen identity, and provides human-governed escalation.

### Product Promise

> **Tell us what went wrong. We'll identify who is responsible, enforce what needs to happen next, verify the evidence, and keep you in control until the grievance is genuinely resolved.**

### One-Sentence Pitch

**CPGRAMS AI is an AI-powered grievance accountability layer that intelligently routes complaints, measures severity, enforces SLA-driven action, validates resolution evidence, prevents ownership ping-pong, protects complainant privacy, and provides human-governed escalation when resolution is disputed.**

### Core Conceptual Shift

```text
OLD
AI helps citizens file and track complaints.

                    ↓

NEW
AI helps ensure someone actually takes responsibility
for resolving the complaint.
```

