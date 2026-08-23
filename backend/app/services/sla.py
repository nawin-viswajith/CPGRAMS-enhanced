"""Deterministic SLA engine. Severity determines urgency; application code
converts it into an enforceable deadline — see PROMPT.md #16."""

from datetime import datetime, timedelta, timezone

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
