# Citizen Login, Session & Authentication — CPGRAMS Enhanced

## Purpose

Authentication is part of the citizen experience.

The goal is not merely to demonstrate JWT authentication.

The goal is:

> **"The citizen should not have to fight the government portal before they can report a problem."**

Government-service portals can create friction through repeated login, unexpected session expiry, OTP interruptions, and loss of form progress.

The platform should provide a simple, reliable authentication experience.

---

## Authentication Architecture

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

---

## Session Management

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

---

## Session Expiry UX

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

---

## Login UX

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

---

## Roles

Support:

- `CITIZEN`
- `OFFICER`
- `GRIEVANCE_OFFICER`
- `SUPERVISOR`
- `VERIFICATION_AGENT`

Example:

```text
CITIZEN
 → Citizen Portal

OFFICER
 → Department Workspace

GRIEVANCE_OFFICER
 → Escalation / Follow-up

SUPERVISOR
 → Team Oversight

VERIFICATION_AGENT
 → Transfer / Evidence Review
```

Authorization must be enforced by the FastAPI backend.

Do **not** rely on frontend UI hiding buttons as a security mechanism.

---

## Security Principles

- Never store sensitive citizen data inside JWT claims.
- Prefer `HttpOnly + Secure + SameSite` cookies for browser authentication.
- Validate JWT signature and expiry on every protected request.
- Validate session existence and revocation server-side.
- Rotate refresh/session credentials where appropriate.
- Revoke sessions on logout.
- Do not expose tokens unnecessarily to JavaScript.
- Use synthetic citizen/officer data for the PoC.
- Clearly distinguish demo authentication from real government identity verification.

---

## Citizen-First Principle

Authentication should disappear into the background.

The citizen should think:

> **"I logged in and my complaint is safe."**

Not:

> **"Why did the government website log me out again?"**

The authentication system exists to protect the citizen's complaint and identity while minimizing friction.

---

## Hackathon Demonstration

The authentication flow should support the main demo without becoming the main demo.

The judge should see:

1. Citizen signs in.
2. Citizen starts a complaint.
3. Complaint draft is preserved.
4. Session remains active during normal use.
5. Session-expiry handling can be demonstrated if useful.
6. Citizen returns to the same complaint context.
7. Protected case data is only accessible to the appropriate authenticated user.

Do not spend excessive development time building a production identity provider.

The authentication layer should be believable, secure-by-design, and polished enough to support the citizen journey.
