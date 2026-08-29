"""Deterministic SLA engine. Severity determines urgency; application code
converts it into an enforceable deadline — see PROMPT.md #16."""

from datetime import datetime, timedelta, timezone

from app.services.audit import log_event

# Statuses where a grievance is still someone's open responsibility — mirrors
# the set already used to scope the officer dashboard queue. A case in any
# other status (RESOLVED, CLOSED, CLOSED_NOT_A_GRIEVANCE, ...) cannot be
# "overdue" even if its deadline has technically passed.
OPEN_STATUSES = {
    "SUBMITTED", "ROUTED", "ASSIGNED", "ACTION_PENDING", "ACTION_IN_PROGRESS",
    "TRANSFER_REQUESTED", "TRANSFER_BLOCKED", "EVIDENCE_SUBMITTED", "EVIDENCE_REVIEW",
    "HITL_REVIEW", "DISPUTED", "REOPENED", "ESCALATED",
}

# (min_score, priority, hours) — configurable prototype defaults, not a claim
# about actual statutory SLA rules (PROMPT.md #16).
SEVERITY_BANDS: list[tuple[int, str, int]] = [
    (90, "CRITICAL", 24),
    (75, "HIGH", 48),
    (50, "MEDIUM", 72),
    (0, "NORMAL", 120),
]


def severity_band(score: int) -> tuple[str, int]:
    for min_score, priority, hours in SEVERITY_BANDS:
        if score >= min_score:
            return priority, hours
    return "NORMAL", 120


def compute_sla(*, severity_score: int, rule_default_sla_hours: int) -> tuple[str, int, datetime]:
    priority, band_hours = severity_band(severity_score)
    # A category's normal-tier baseline (e.g. a 12-day EPF correction cycle)
    # is respected when urgency is low; once severity escalates, the tighter
    # severity-driven deadline always wins.
    if severity_score < 50 and rule_default_sla_hours > band_hours:
        hours = rule_default_sla_hours
    else:
        hours = band_hours
    deadline = datetime.now(timezone.utc) + timedelta(hours=hours)
    return priority, hours, deadline


def is_overdue(grievance) -> bool:
    if grievance.status not in OPEN_STATUSES or not grievance.deadline_at:
        return False
    deadline = grievance.deadline_at
    if deadline.tzinfo is None:
        deadline = deadline.replace(tzinfo=timezone.utc)
    return deadline < datetime.now(timezone.utc)


def refresh_overdue_state(db, grievances: list) -> None:
    """Lazily detect newly-overdue grievances whenever anyone reads them.

    There's no background scheduler in this PoC (PROMPT.md #12: keep
    infrastructure boring) — a real deployment would flip this on a cron
    tick. Instead, `sla_violated` is (re)computed and persisted, plus an
    audit event fires, the moment the case is next fetched by anyone
    (officer dashboard, case detail, citizen tracking) rather than the
    instant the deadline actually passes. PROMPT.md #17 wants "SLA expires
    -> officer notified -> supervisor escalation -> audit event"; this
    covers the detection + audit-event + supervisor-visibility parts (a
    supervisor already sees any case assigned to them via
    `supervisor_officer_id`) — there's no notification/messaging system in
    this PoC to page anyone.
    """
    newly_overdue = [g for g in grievances if is_overdue(g) and not g.sla_violated]
    if not newly_overdue:
        return

    for g in newly_overdue:
        g.sla_violated = True
        db.add(g)
    db.commit()

    for g in newly_overdue:
        log_event(
            db, grievance_id=g.id, actor_type="SYSTEM", action="SLA_VIOLATED",
            description=(
                f"Response deadline ({g.sla_hours}h) passed without resolution — escalated to the "
                "supervisor for follow-up." if g.supervisor_officer_id else
                f"Response deadline ({g.sla_hours}h) passed without resolution. No supervisor is assigned "
                "to escalate to — routed for manual follow-up."
            ),
            rule_source="sla_engine", icon="alert",
        )
