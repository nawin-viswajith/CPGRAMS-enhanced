"""Deterministic severity scoring. AI extracts signals (category, locality,
entities) upstream; this module performs the arithmetic — see PROMPT.md #15
("Do NOT ask the LLM to perform the final arithmetic")."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.grievance import Grievance

UNRESOLVED_STATUSES = {
    "SUBMITTED", "CLASSIFYING", "ROUTED", "ASSIGNED", "ACTION_PENDING",
    "ACTION_IN_PROGRESS", "TRANSFER_REQUESTED", "TRANSFER_BLOCKED",
    "EVIDENCE_SUBMITTED", "EVIDENCE_REVIEW", "HITL_REVIEW", "RESOLUTION_PENDING",
    "DISPUTED", "REOPENED", "ESCALATED",
}

CLUSTER_WINDOW_DAYS = 30
RECENT_WINDOW_DAYS = 14


@dataclass
class SeverityFactor:
    factor: str
    points: int
    description: str


def _locality_matches(a: str | None, b: str | None) -> bool:
    if not a or not b:
        return False
    a, b = a.lower().strip(), b.lower().strip()
    return a == b or a in b or b in a


def find_similar_grievances(
    db: Session,
    *,
    category: str | None,
    locality: str | None,
    district: str | None,
    exclude_id: str | None = None,
    window_days: int = CLUSTER_WINDOW_DAYS,
) -> list[Grievance]:
    if not category:
        return []
    cutoff = datetime.now(timezone.utc) - timedelta(days=window_days)
    query = db.query(Grievance).filter(Grievance.category == category, Grievance.created_at >= cutoff)
    if exclude_id:
        query = query.filter(Grievance.id != exclude_id)
    candidates = query.all()

    if locality:
        candidates = [g for g in candidates if _locality_matches(g.locality, locality)]
    elif district:
        candidates = [g for g in candidates if g.district == district]
    return candidates


def compute_severity(
    db: Session,
    *,
    category: str | None,
    locality: str | None,
    district: str | None,
    citizen_user_id: str,
    exclude_id: str | None = None,
) -> tuple[int, list[SeverityFactor], list[Grievance]]:
    similar = find_similar_grievances(
        db, category=category, locality=locality, district=district, exclude_id=exclude_id
    )
    factors: list[SeverityFactor] = []

    unique_citizens = {g.citizen_user_id for g in similar} - {citizen_user_id}
    if len(unique_citizens) >= 3:
        factors.append(SeverityFactor(
            "UNIQUE_COMPLAINANTS", 20,
            f"{len(unique_citizens)} other residents independently reported this issue",
        ))
    elif len(unique_citizens) >= 1:
        factors.append(SeverityFactor(
            "UNIQUE_COMPLAINANTS", 10,
            f"{len(unique_citizens)} other resident(s) reported a related issue",
        ))

    total_similar = len(similar)
    if total_similar >= 8:
        factors.append(SeverityFactor(
            "SAME_LOCALITY_VOLUME", 20,
            f"{total_similar} similar complaints recorded in this locality in the last {CLUSTER_WINDOW_DAYS} days",
        ))
    elif total_similar >= 3:
        factors.append(SeverityFactor(
            "SAME_LOCALITY_VOLUME", 10,
            f"{total_similar} similar complaints recorded in this locality in the last {CLUSTER_WINDOW_DAYS} days",
        ))

    recent_cutoff = datetime.now(timezone.utc) - timedelta(days=RECENT_WINDOW_DAYS)
    recent = [g for g in similar if _aware(g.created_at) >= recent_cutoff]
    if len(recent) >= 3:
        factors.append(SeverityFactor(
            "REPEATED_WITHIN_PERIOD", 15,
            f"{len(recent)} of those complaints were filed within the last {RECENT_WINDOW_DAYS} days",
        ))
    elif len(recent) >= 1:
        factors.append(SeverityFactor(
            "REPEATED_WITHIN_PERIOD", 7,
            f"{len(recent)} related complaint filed within the last {RECENT_WINDOW_DAYS} days",
        ))

    unresolved = [g for g in similar if g.status in UNRESOLVED_STATUSES]
    if len(unresolved) >= 2:
        factors.append(SeverityFactor(
            "EXISTING_UNRESOLVED_CASES", 15,
            f"{len(unresolved)} related complaints are still unresolved",
        ))
    elif len(unresolved) >= 1:
        factors.append(SeverityFactor(
            "EXISTING_UNRESOLVED_CASES", 7,
            f"{len(unresolved)} related complaint is still unresolved",
        ))

    if any(g.sla_violated for g in similar):
        factors.append(SeverityFactor(
            "PREVIOUS_SLA_VIOLATIONS", 10,
            "At least one related complaint already missed its response deadline",
        ))

    if any(g.transfer_attempt_count > 0 for g in similar):
        factors.append(SeverityFactor(
            "PREVIOUS_TRANSFER_HISTORY", 5,
            "At least one related complaint was previously passed between departments",
        ))

    score = min(100, sum(f.points for f in factors))
    return score, factors, similar


def _aware(dt: datetime) -> datetime:
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
