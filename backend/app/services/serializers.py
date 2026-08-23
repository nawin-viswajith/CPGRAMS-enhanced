import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.grievance import Grievance
from app.models.org import Officer, Organization, ResponsibilityRule
from app.schemas.grievance import GrievanceOut, OfficerBrief, OrganizationBrief


def _aware(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def to_org_brief(db: Session, org_id: str | None) -> OrganizationBrief | None:
    if not org_id:
        return None
    org = db.get(Organization, org_id)
    return OrganizationBrief.model_validate(org) if org else None


def to_officer_brief(db: Session, officer_id: str | None) -> OfficerBrief | None:
    if not officer_id:
        return None
    officer = db.get(Officer, officer_id)
    return OfficerBrief.model_validate(officer) if officer else None


def to_grievance_out(db: Session, g: Grievance) -> GrievanceOut:
    supporting_ids = json.loads(g.supporting_organization_ids_json or "[]")
    deadline = _aware(g.deadline_at)
    now = datetime.now(timezone.utc)
    time_remaining = int((deadline - now).total_seconds()) if deadline else None

    required_evidence: list[str] = []
    transfer_allowed = True
    if g.responsibility_rule_id:
        rule = db.get(ResponsibilityRule, g.responsibility_rule_id)
        if rule:
            required_evidence = json.loads(rule.required_evidence_json or "[]")
            transfer_allowed = rule.transfer_allowed

    return GrievanceOut(
        id=g.id, code=g.code, citizen_text=g.citizen_text, original_language=g.original_language,
        input_mode=g.input_mode, sensitive_mode=g.sensitive_mode,
        state=g.state, district=g.district, locality=g.locality,
        category=g.category, sub_category=g.sub_category,
        entities=json.loads(g.entities_json or "[]"),
        classification_confidence=g.classification_confidence, classification_source=g.classification_source,
        primary_organization=to_org_brief(db, g.primary_organization_id),
        supporting_organizations=[o for o in (to_org_brief(db, oid) for oid in supporting_ids) if o],
        responsibility_reason=g.responsibility_reason, responsibility_confident=g.responsibility_confident,
        required_evidence=required_evidence, transfer_allowed=transfer_allowed,
        severity_score=g.severity_score, severity_breakdown=json.loads(g.severity_breakdown_json or "[]"),
        priority=g.priority,
        sla_hours=g.sla_hours, deadline_at=deadline, sla_violated=g.sla_violated,
        time_remaining_seconds=time_remaining,
        assigned_officer=to_officer_brief(db, g.assigned_officer_id),
        supervisor_officer=to_officer_brief(db, g.supervisor_officer_id),
        status=g.status, transfer_attempt_count=g.transfer_attempt_count,
        resolution_summary=g.resolution_summary,
        parent_grievance_id=g.parent_grievance_id, dependency_type=g.dependency_type,
        created_at=g.created_at, updated_at=g.updated_at,
    )
