import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.audit import AuditEvent
from app.utils.ids import new_id


def log_event(
    db: Session,
    *,
    grievance_id: str,
    actor_type: str,
    action: str,
    description: str,
    actor_id: str | None = None,
    actor_name: str | None = None,
    reason: str | None = None,
    ai_decision: dict | None = None,
    confidence: float | None = None,
    rule_source: str | None = None,
    human_override: bool = False,
    icon: str = "info",
) -> AuditEvent:
    event = AuditEvent(
        id=new_id("EVT"),
        grievance_id=grievance_id,
        timestamp=datetime.now(timezone.utc),
        actor_type=actor_type,
        actor_id=actor_id,
        actor_name=actor_name,
        action=action,
        description=description,
        reason=reason,
        ai_decision_json=json.dumps(ai_decision) if ai_decision is not None else None,
        confidence=confidence,
        rule_source=rule_source,
        human_override=human_override,
        icon=icon,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def get_timeline(db: Session, grievance_id: str) -> list[AuditEvent]:
    return (
        db.query(AuditEvent)
        .filter(AuditEvent.grievance_id == grievance_id)
        .order_by(AuditEvent.timestamp.asc())
        .all()
    )
