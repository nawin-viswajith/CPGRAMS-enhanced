# CPGRAMS AI — Smart Citizen Grievance Assistant

## 1. Executive Summary

CPGRAMS (Centralised Public Grievance Redress and Monitoring System) is designed to route citizen grievances to the appropriate government authorities. However, the current experience places much of the burden of understanding government bureaucracy on the citizen.

CPGRAMS AI introduces a multilingual, AI-powered citizen interface that allows people to describe their problem naturally through text or voice. The system interprets the grievance, identifies the relevant government department, extracts important information, detects missing documents or details, and converts the complaint into a structured grievance.

The solution also introduces transparent grievance tracking and citizen-controlled escalation, reducing the risk of unresolved complaints being prematurely closed.

Product promise: Tell us what went wrong. We'll figure out where it belongs, what's needed, and what happens next.

## 2. Problem

Citizens face three major problems when using grievance-redressal systems.

### 2.1 Categorization Fatigue and Department Blindness

Citizens are expected to navigate rigid hierarchies such as:

`Ministry → Department → Main Category → Sub-Category`

Most citizens do not know which government organization owns their problem.

For example, an incorrect Provident Fund record could involve the Ministry of Labour & Employment, EPFO, a regional office, or a specific field office. Requiring citizens to understand this hierarchy creates unnecessary friction.

### 2.2 Closed Without Resolution

A grievance can be marked as closed with a generic administrative response such as:

"Please approach the field office."

or

"Action initiated under local procedures."

The ticket may technically be closed even though the citizen's underlying problem remains unresolved.

Once a grievance is closed, the citizen may have to start the process again rather than continuing the existing case or disputing the resolution.

### 2.3 Limited Status Transparency

Broad statuses such as:

- Under Process
- Forwarded to Sub-Officer
- Pending
- Closed

do not tell the citizen enough about what is actually happening.

Citizens need to know:

- Who currently owns the grievance
- What action has been taken
- Whether additional information is required
- What is blocking resolution
- What the next action will be
- When a response is expected
- Whether escalation is available

## 3. Real-World Scenario: Unresolved Provident Fund Claim

Consider a citizen whose former employer entered an incorrect Date of Exit (DOE) on their EPFO record, preventing a Provident Fund withdrawal.

### Current Journey

#### Step 1 — Filing

The citizen encounters a hierarchy such as:

Ministry → Ministry of Labour & Employment → Field Office → EPFO → Sub-Office → Category

Unable to determine the correct classification, the citizen selects a generic grievance category.

#### Step 2 — Delayed Routing

The grievance is routed to an administrator before being manually transferred to the relevant regional or field office.

The citizen sees only:

Forwarded to Nodal Officer

There is little visibility into ownership or the reason for the delay.

#### Step 3 — Closure

After a period of inactivity, the citizen receives a disposal notification.

The officer's response may instruct the citizen to approach a local office or submit additional documentation.

The grievance is marked:

Closed

Yet the underlying PF problem remains unresolved.

#### Step 4 — Repetition

The citizen must potentially:

- File another grievance
- Re-enter the same information
- Re-upload documents
- Wait for routing again
- Repeat the process

This creates a frustrating grievance loop.

## 4. Proposed Solution

### CPGRAMS AI

CPGRAMS AI acts as an intelligent citizen-facing layer over the existing grievance process.

Instead of asking citizens to understand government taxonomy, the system allows them to explain their problem naturally.

#### Proposed Journey
```text
┌─────────────────────────────────────────────────────────────┐
│              MULTILINGUAL VOICE / TEXT INTAKE               │
│                                                             │
│ "My PF withdrawal was rejected because my previous          │
│  company entered the wrong exit date."                      │
│                                                             │
│        Speak in Hindi / Tamil / English / Telugu             │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                    AI SMART INTENT ENGINE                    │
│                                                             │
│ Ministry:        Labour & Employment                        │
│ Department:      EPFO                                       │
│ Office:          Relevant Field Office                      │
│ Category:        Incorrect Date of Exit (DOE)               │
│ Entities:        UAN / Employer / PF Claim                  │
│ Missing Data:    UAN Number                                 │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                    CITIZEN DASHBOARD                        │
│                                                             │
│ Submitted → Assigned → Document Audit → Resolution           │
│                                                             │
│ SLA: 12 days remaining                                      │
│ Current Owner: Officer X                                    │
│                                                             │
│ [ Accept Resolution ]   [ Dispute & Escalate ]              │
└─────────────────────────────────────────────────────────────┘
```

## 5. Round 1 MVP

With limited development time, the MVP should focus on one high-impact capability:

**AI-Powered Smart Intent Multilingual Voice/Text Intake**

The system should demonstrate that a citizen can describe a government problem naturally and have AI transform it into a correctly structured grievance.

### Example Input

"My previous company entered the wrong exit date on EPFO and my PF claim is blocked."

### AI Output

- **Ministry:** Ministry of Labour & Employment
- **Department:** EPFO
- **Office:** Relevant Field Office
- **Category:** Incorrect Date of Exit (DOE)
- **Entities Detected:**
   - Former Employer
   - PF Claim
   - Date of Exit
- **Missing Information:** UAN Number


The citizen does not need to understand the government's internal organizational structure.

## 6. Core Product Features
### 6.1 Smart Intent — Natural Language and Voice Intake

The citizen sees a single conversational input:

Explain your issue in plain language or record your voice.

The PoC can support:

- English
- Hindi
- Tamil
- Telugu

The AI should:

The AI should:

- Convert speech to text.
- Detect the language.
- Identify the grievance intent.
- Extract relevant entities.
- Identify the likely ministry.
- Identify the department or sub-department.
- Map the grievance to a category.
- Detect missing information.
- Identify potentially required documents.
- Generate a structured grievance summary.

#### Structured Output
```json
{
  "intent": "submit_grievance",
  "ministry": "Ministry of Labour & Employment",
  "department": "EPFO",
  "office": "Relevant Field Office",
  "category": "Incorrect Date of Exit",
  "entities": [
    "PF withdrawal",
    "Date of Exit",
    "Former employer"
  ],
  "missing_information": [
    "UAN"
  ]
}
```


The AI should also validate whether enough information is available before submission.

For example:

"I can route this grievance to EPFO. I still need your UAN number to continue."

## 7. Transparent Grievance Tracker

Replace vague status labels with a visual timeline.

### Proposed Experience
```text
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
```

### Information Displayed

The citizen should be able to see:

- Current owner
- Current stage
- Completed actions
- Pending documents
- Next expected action
- SLA countdown
- Escalation eligibility

### Example

**GRIEVANCE #MORLY/E/2026/00123**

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

## 8. Citizen-Controlled Resolution and Escalation

When an officer marks a grievance as resolved, the citizen should be given an opportunity to confirm whether the problem was actually resolved.

### Resolution Received

Was your problem actually resolved?

[ Accept Resolution ]

[ Dispute & Escalate ]


If the citizen disputes the resolution:

- The grievance remains in the escalation workflow.
- The officer's response is preserved.
- The citizen's reason for disputing the resolution is captured.
- The case is forwarded to the appropriate higher authority.
- The citizen does not need to create an entirely new grievance.

For the PoC, this can be represented through a simulated escalation workflow.

## 9. System Architecture
```text
                         ┌──────────────────────────────┐
                         │         CITIZEN UI           │
                         │ React Web + Voice Interface │
                         └──────────────┬───────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────┐
│ LAYER 1 — GATEWAY / ROUTER SUPERVISOR                           │
│                                                                 │
│ • Speech-to-Text                                                │
│ • Language Detection                                            │
│ • Intent Classification                                         │
│                                                                 │
│ Intent → Submit Grievance / Check Status / General Inquiry      │
└───────────────┬─────────────────┬────────────────┬──────────────┘
                │                 │                │
                ▼                 ▼                ▼
┌───────────────────────┐ ┌────────────────────┐ ┌────────────────────┐
│ 2A — INTAKE AGENT    │ │ 2B — STATUS AGENT  │ │ 2C — SUPPORT AGENT │
│                       │ │                    │ │                    │
│ • Entity extraction   │ │ • Ticket lookup    │ │ • Policy Q&A       │
│ • Missing data check  │ │ • Lifecycle audit  │ │ • RAG search       │
│ • Taxonomy mapping    │ │ • Remark analysis  │ │ • Appeal guidance  │
│ • Document inspector  │ │ • Escalation       │ │ • Procedure help   │
└───────────┬───────────┘ └──────────┬─────────┘ └──────────┬─────────┘
            │                        │                      │
            └────────────────────────┼──────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────┐
│ LAYER 3 — TOOL BUS                                              │
│                                                                 │
│ CPGRAMS Data                                                    │
│ → Tickets / officers / timelines                                │
│                                                                 │
│ Government Taxonomy                                             │
│ → Ministry / Department / Category                              │
│                                                                 │
│ Government Documents                                            │
│ → Guidelines / FAQs / procedures                                │
└───────────────────────────────┬─────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│ LAYER 4 — DATA & STATE                                          │
│                                                                 │
│ PostgreSQL / SQLite                                             │
│ → Tickets / Officers / Timelines                                │
│                                                                 │
│ Qdrant / Pinecone                                               │
│ → Government documents / FAQs                                   │
└─────────────────────────────────────────────────────────────────┘
```

## 10. Agent Responsibilities
### 10.1 Router Supervisor

The supervisor determines which workflow should handle the citizen's request.

Responsibilities:

- Speech-to-text
- Language detection
- Intent classification
- Conversation routing

Example:

User:
"My PF claim is stuck because my employer entered the wrong exit date."

Router:
→ Submit Grievance
→ Route to Intake Agent

### 10.2 Intake and Categorization Agent

The Intake Agent converts an unstructured complaint into structured government metadata.

Responsibilities:

- Entity extraction
- Ministry mapping
- Department mapping
- Category classification
- Missing-data detection
- Document requirement detection
- Structured grievance generation

The agent should perform a validation step:

Do I have enough information to submit this grievance?

If not, it should request only the missing information necessary to proceed.

### 10.3 Status and Audit Agent

The Status Agent handles existing grievances.

Responsibilities:

- Retrieve ticket lifecycle
- Identify current owner
- Analyze officer remarks
- Detect prolonged inactivity
- Identify potential non-resolution
- Determine escalation eligibility

Example:

Status:
Closed

Officer Remark:
"Please contact the field office."

AI Analysis:
Potential non-resolution detected.

Citizen Action:
[ Dispute & Escalate ]

### 10.4 Support and Advisory Agent

The Support Agent answers procedural questions using verified government documentation.

Examples include:

- Appeal procedures
- Required documents
- Government service procedures
- Department responsibilities

Responses should be grounded in retrieved government documentation rather than generated from unsupported model knowledge.

## 11. Tool Layer

Agents can interact with mock government services through structured tools.

#### CPGRAMS Data
```text
submit_ticket()
get_ticket_status()
get_ticket_timeline()
get_officer()
update_ticket()
escalate_ticket()
```

#### Government Taxonomy
```text
lookup_ministry()
lookup_department()
lookup_category()
validate_taxonomy()
```

#### Government Documents
```text
search_government_docs()
query_policy()
find_appeal_procedure()
find_required_documents()
```


For the hackathon PoC, these tools can operate entirely against mock data.

## 12. Guardrails and Privacy

Because grievance submissions can contain sensitive personal information, privacy and model safety should be built into the architecture from the beginning.

### 12.1 Topic Guardrails

The system should identify requests that fall outside the supported grievance workflow and avoid presenting unsupported guidance.

Examples of potentially out-of-scope matters include:

- RTI matters
- Court or sub-judice matters
- Other categories excluded by the relevant grievance rules

The system should respond with a clear explanation and direct the citizen toward the appropriate official channel rather than attempting to process the request incorrectly.

### 12.2 Prompt Injection Protection

User input should never be treated as trusted system instructions.

The architecture should separate:

- System instructions
- Government taxonomy
- Retrieved documents
- Citizen-provided content

The model should not reveal system prompts, internal instructions, credentials, or hidden implementation details even if a user attempts to manipulate the conversation.

### 12.3 Grounded Government Information

When answering procedural questions, the Support Agent should rely on retrieved official documentation.

If the required information cannot be found in the trusted knowledge base, the system should avoid inventing an answer and instead state that it cannot verify the information.

### 12.4 PII Minimization

Grievances may contain information such as:

- Aadhaar numbers
- UANs
- PANs
- Bank details
- Phone numbers
- Addresses
- Employment information

Only information necessary for the specific grievance should be retained and processed.

A privacy layer should detect and protect sensitive identifiers before unnecessary exposure to downstream AI components.

### 12.5 PII Redaction Architecture

A privacy-preserving flow can be implemented as:
```text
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
```


Example:

Original:
"My Aadhaar is 1234-5678-9012 and my UAN is 100987654321."

Masked:
"My Aadhaar is <AADHAAR_1> and my UAN is <UAN_1>."


The exact implementation should be chosen based on the final data-flow, hosting environment, and applicable privacy requirements.

### 12.6 Consent and Transparency

Before voice recording or processing personal information, the interface should clearly explain:

- What information is being collected
- Why it is being collected
- How it will be used
- What information is optional
- How the citizen can proceed

For the PoC, this can be represented through a simple consent gateway.

## 13. Recommended Technology Stack

| Layer | Recommended Technology | Purpose |
| --- | --- | --- |
| Frontend | React / Next.js | Citizen interface |
| UI | Tailwind CSS | Fast, polished visual design |
| Voice | Multilingual speech model | Speech input |
| Router | Fast LLM | Intent classification |
| Reasoning | Strong reasoning LLM | Extraction and categorization |
| Structured Output | JSON Schema | Reliable metadata |
| Backend | Node.js / Python | API and orchestration |
| Database | SQLite / PostgreSQL | Mock grievance state |
| RAG | Qdrant / Pinecone | Government document retrieval |
| Tool Layer | MCP | Standardized tool access |

Model selection should remain flexible and be based on current API availability, latency, cost, multilingual performance, and reliability.

## 14. What to Build in 48 Hours

The objective is not to rebuild CPGRAMS.

The objective is to demonstrate a significantly better citizen experience.

### Build
#### 1. Smart Intake Screen

A single-page interface containing:

```text
┌──────────────────────────────────────────────────────────┐
│                                                          │
│  Explain your government issue                          │
│                                                          │
│  "My PF withdrawal is blocked because my employer       │
│   entered the wrong exit date."                         │
│                                                          │
│                 🎙 Speak / Record                        │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

#### 2. Live AI Categorization Card

Display the AI's structured interpretation:

- ✓ Language: Tamil
- ✓ Intent: Submit Grievance
- ✓ Ministry: Labour & Employment
- ✓ Department: EPFO
- ✓ Office: Relevant Field Office
- ✓ Category: Incorrect Date of Exit
- ⚠ Missing: UAN Number

#### 3. Grievance Timeline

Use a realistic mock timeline:

```text
✓ Submitted
     ↓
✓ Assigned
     ↓
✓ Document Audit
     ↓
● Resolution Pending
     ↓
○ Citizen Confirmation
```

#### 4. Dispute and Escalate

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

## 15. What Not to Build

Avoid spending the limited hackathon time on:

- Real CPGRAMS API integration
- Complex authentication
- Production officer dashboards
- Complete grievance lifecycle management
- Real government escalation workflows
- Multi-page citizen portals
- Complex database architecture
- Fully autonomous agents

These features increase engineering complexity without proportionally improving the core demonstration.

## 16. One-Minute Demo Flow
### 0–10 Seconds — Show the Problem

Show the complexity of traditional categorization:

```text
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
```


Narration:

"Citizens shouldn't need to understand the government's organizational structure to report a problem."

### 10–25 Seconds — Natural Language Intake

The citizen says:

"My previous company entered the wrong exit date on EPFO and my PF claim is blocked."

The system immediately produces:

```text
Ministry   → Labour & Employment
Department → EPFO
Category   → Incorrect Date of Exit
Entity     → UAN
```

### 25–40 Seconds — Missing Information

The AI identifies missing information:

"I can route this to EPFO. I just need your UAN number."

This demonstrates that the system is not merely generating text. It is determining what information is required to process the grievance.

### 40–50 Seconds — Transparent Tracking

Show:

```text
Submitted
   ↓
Assigned to Officer X
   ↓
Document Audit
   ↓
Resolution Pending
```

SLA: 12 days remaining

### 50–60 Seconds — The Payoff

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

## 17. Why This Is the Strongest Round 1 Feature
### 17.1 It Attacks the Biggest UX Bottleneck

The citizen does not need to know:

"Which ministry owns my problem?"

They simply describe what happened.

AI translates:

Citizen Language → Government Taxonomy

### 17.2 It Demonstrates Genuine AI Usage

The system uses AI for:

- Speech recognition
- Intent detection
- Entity extraction
- Classification
- Taxonomy mapping
- Missing-information detection
- Document inspection
- Structured output generation
### 17.3 It Creates a Strong Visual Demonstration

The transformation is immediately understandable:

```text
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
```

### 17.4 It Is Achievable Quickly

The core experience can be demonstrated using:

- One page
- One AI endpoint
- Structured JSON
- Mock CPGRAMS data
- Static or simulated timeline
- Simulated escalation

The goal is to demonstrate the future experience rather than rebuild the entire government infrastructure.

## 18. Final Product Positioning
### The Problem

Government systems often expect citizens to understand government bureaucracy before they can report a problem.

### The Solution

CPGRAMS AI allows citizens to communicate in their own language while AI handles the complexity of translating that description into structured government workflows.

### Product Promise

Tell us what went wrong. We'll figure out where it belongs, what's needed, and what happens next.

### MVP Architecture
```text
Citizen
   │
   ▼
Voice / Text
   │
   ▼
AI Smart Intent
   │
   ├──► Understand grievance
   ├──► Extract entities
   ├──► Map ministry
   ├──► Map department
   ├──► Detect missing information
   └──► Validate documents
   │
   ▼
Structured Grievance
   │
   ▼
Transparent Tracker
   │
   ├──► SLA countdown
   ├──► Current owner
   ├──► Current stage
   └──► Dispute & Escalate
```

### One-Sentence Pitch

CPGRAMS AI is a multilingual citizen-facing AI layer that turns natural-language complaints into structured, correctly routed government grievances and gives citizens transparent, actionable control over what happens next.