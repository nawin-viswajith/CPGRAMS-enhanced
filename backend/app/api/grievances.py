import json
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.ai.langgraph_workflow import run_intake_workflow
from app.ai.validity import assess_grievance_validity
from app.auth.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.auth import User
from app.models.dispute import Dispute
from app.models.evidence import EvidenceReview
from app.models.grievance import Grievance
from app.models.hitl import HitlCase, HitlReview
from app.models.org import Officer, Organization
from app.services.geolocation import get_client_ip, resolve_ip_location
from app.schemas.grievance import (
    DisputeCreateRequest, DisputeOut, GrievanceCreateRequest, GrievanceListItem,
    GrievanceOut, TimelineEventOut,
)
from app.schemas.transfer import HitlCaseOut, HitlReviewOut
from app.services.audit import get_timeline, log_event
from app.services.hitl import run_hitl_review
from app.services.serializers import to_grievance_out
from app.services.sla import refresh_overdue_state
from app.utils.ids import new_id

router = APIRouter(prefix="/api/grievances", tags=["grievances"])
logger = logging.getLogger("app.grievances")

CLOSED_STATUSES = {"RESOLVED", "CLOSED"}


def _next_code(db: Session) -> str:
    count = db.query(Grievance).count() + 1
    return f"CPG-2026-{count:05d}"


def _authorize_view(user: User, g: Grievance, db: Session) -> None:
    if user.role == "CITIZEN":
        if g.citizen_user_id != user.id:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "You can only view your own complaints")
        return
    # Officer-family roles: PoC-level authorization — any authenticated
    # officer persona may view case detail (RBAC is enforced for citizens
    # and for all *mutating* officer actions via require_roles).
    return


@router.post("", response_model=GrievanceOut)
def create_grievance(
    payload: GrievanceCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("CITIZEN")),
):
    now = datetime.now(timezone.utc)

    # Sensitive Mode means "protect my identity" — that extends to not even
    # capturing IP/location metadata for this submission, not just hiding it
    # from the responding officer's view.
    submission_ip, submission_location = None, None
    if not payload.sensitive_mode:
        ip = get_client_ip(request)
        submission_ip = ip if ip != "unknown" else None
        location = resolve_ip_location(ip)
        submission_location = location.display if location else None

    grievance = Grievance(
        id=new_id("GRV"),
        code=_next_code(db),
        citizen_user_id=user.id,
        citizen_text=payload.citizen_text,
        original_language=payload.original_language,
        input_mode=payload.input_mode,
        sensitive_mode=payload.sensitive_mode,
        state=payload.state,
        district=payload.district,
        locality=payload.locality,
        postal_code=payload.postal_code,
        submission_ip=submission_ip,
        submission_location=submission_location,
        status="SUBMITTED",
        created_at=now,
        updated_at=now,
    )
    db.add(grievance)
    db.commit()
    db.refresh(grievance)
    logger.info(
        "grievance_submitted id=%s code=%s citizen=%s ip=%s location=%s sensitive=%s",
        grievance.id, grievance.code, user.id, submission_ip, submission_location, payload.sensitive_mode,
    )

    log_event(
        db, grievance_id=grievance.id, actor_type="CITIZEN", actor_id=user.id, actor_name=user.name,
        action="SUBMITTED",
        description="Complaint registered."
        + (" Sensitive Mode enabled — citizen identity is protected from the responding agency." if payload.sensitive_mode else ""),
        icon="submit",
    )

    # CPGRAMS protocol: a GRO may close a submission as SPAM/FRIVOLOUS (no
    # Action Taken Report, no officer workload) or as out of the scheme's
    # scope (RTI/sub-judice/religious/service-matter/suggestion/sovereignty),
    # stating the rule position to the citizen instead of routing it for
    # action. Run that gate before responsibility/severity/SLA/assignment so
    # a spam or out-of-scope submission never consumes an officer's queue.
    validity = assess_grievance_validity(payload.citizen_text)
    if not validity.valid:
        grievance.status = "CLOSED_NOT_A_GRIEVANCE"
        grievance.category = validity.category
        grievance.classification_confidence = validity.confidence
        grievance.classification_source = validity.source
        grievance.resolution_summary = validity.reason
        db.add(grievance)
        db.commit()
        db.refresh(grievance)

        logger.info(
            "grievance_closed_not_actionable id=%s code=%s category=%s source=%s",
            grievance.id, grievance.code, validity.category, validity.source,
        )
        log_event(
            db, grievance_id=grievance.id, actor_type="AI" if validity.source == "LLM" else "SYSTEM",
            action="CLOSED_NOT_A_GRIEVANCE",
            description="Closed without assignment — not accepted as a grievance under CPGRAMS scope. "
            + validity.reason,
            confidence=validity.confidence, rule_source="grievance_validity_check", icon="alert",
        )
        return to_grievance_out(db, grievance)

    result = run_intake_workflow(
        db, grievance_id=grievance.id, citizen_text=payload.citizen_text, citizen_user_id=user.id,
        locality=payload.locality, district=payload.district,
    )

    grievance.category = result.get("category")
    grievance.sub_category = result.get("sub_category")
    grievance.entities_json = json.dumps(result.get("entities", []))
    grievance.classification_confidence = result.get("classification_confidence")
    grievance.classification_source = result.get("classification_source", "HEURISTIC")
    db.add(grievance)
    db.commit()

    if grievance.category == "UNCLASSIFIED":
        log_event(
            db, grievance_id=grievance.id, actor_type="AI", action="CLASSIFICATION_UNCERTAIN",
            description="AI could not confidently classify this complaint. Routed for manual categorisation.",
            confidence=result.get("classification_confidence"), rule_source="classifier", icon="alert",
        )
    else:
        log_event(
            db, grievance_id=grievance.id, actor_type="AI", action="CLASSIFIED",
            description=f"AI classified this as '{grievance.category}'"
            + (f" / {grievance.sub_category}" if grievance.sub_category else "") + ".",
            confidence=result.get("classification_confidence"),
            rule_source=result.get("classification_source"), icon="ai",
        )

    grievance.responsibility_rule_id = result.get("rule_id")
    grievance.primary_organization_id = result.get("primary_organization_id")
    secondary = result.get("secondary_organization_id")
    grievance.supporting_organization_ids_json = json.dumps([secondary] if secondary else [])
    grievance.responsibility_reason = result.get("responsibility_reason")
    grievance.responsibility_confident = bool(result.get("responsibility_confident", False))
    db.add(grievance)
    db.commit()

    log_event(
        db, grievance_id=grievance.id,
        actor_type="SYSTEM" if grievance.responsibility_confident else "SYSTEM",
        action="RESPONSIBILITY_IDENTIFIED" if grievance.primary_organization_id else "RESPONSIBILITY_UNCERTAIN",
        description=grievance.responsibility_reason or "Responsibility could not be determined.",
        rule_source=grievance.responsibility_rule_id, icon="org" if grievance.primary_organization_id else "alert",
    )

    grievance.severity_score = result.get("severity_score", 0)
    grievance.severity_breakdown_json = json.dumps(result.get("severity_breakdown", []))
    grievance.priority = result.get("priority", "NORMAL")
    grievance.sla_hours = result.get("sla_hours", 120)
    deadline_str = result.get("deadline_at")
    grievance.deadline_at = datetime.fromisoformat(deadline_str) if deadline_str else None
    db.add(grievance)
    db.commit()

    breakdown_desc = "; ".join(f.get("description", "") for f in result.get("severity_breakdown", []))
    log_event(
        db, grievance_id=grievance.id, actor_type="SYSTEM", action="SEVERITY_CALCULATED",
        description=f"Severity {grievance.severity_score}/100 ({grievance.priority})."
        + (f" Factors: {breakdown_desc}." if breakdown_desc else " No aggravating factors detected."),
        rule_source="severity_engine", icon="chart",
    )
    log_event(
        db, grievance_id=grievance.id, actor_type="SYSTEM", action="SLA_SET",
        description=f"Response deadline set to {grievance.sla_hours} hours based on severity/priority.",
        rule_source="sla_engine", icon="clock",
    )

    grievance.assigned_officer_id = result.get("assigned_officer_id")
    grievance.supervisor_officer_id = result.get("supervisor_officer_id")
    grievance.status = "ACTION_PENDING" if grievance.assigned_officer_id else "ROUTED"
    db.add(grievance)
    db.commit()
    db.refresh(grievance)

    if grievance.assigned_officer_id:
        officer = db.get(Officer, grievance.assigned_officer_id)
        log_event(
            db, grievance_id=grievance.id, actor_type="SYSTEM", action="ASSIGNED",
            description=f"Assigned to {officer.designation if officer else 'a grievance officer'}"
            + (f" ({officer.name})" if officer else "") + ".",
            rule_source="assignment_engine", icon="assign",
        )
    else:
        log_event(
            db, grievance_id=grievance.id, actor_type="SYSTEM", action="ROUTED_FOR_REVIEW",
            description="No confident responsibility match — routed to the grievance cell for manual verification.",
            icon="alert",
        )

    return to_grievance_out(db, grievance)


@router.get("", response_model=list[GrievanceListItem])
def list_grievances(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = db.query(Grievance)
    if user.role == "CITIZEN":
        query = query.filter(Grievance.citizen_user_id == user.id)
    else:
        officer = db.query(Officer).filter(Officer.user_id == user.id).first()
        if officer and user.role == "GRIEVANCE_OFFICER":
            query = query.filter(Grievance.assigned_officer_id == officer.id)
        elif officer and user.role == "SUPERVISOR":
            query = query.filter(Grievance.supervisor_officer_id == officer.id)
        # VERIFICATION_AGENT sees everything (transfer/HITL oversight role)

    rows = query.order_by(Grievance.created_at.desc()).limit(200).all()
    refresh_overdue_state(db, rows)
    items = []
    for g in rows:
        org = db.get(Organization, g.primary_organization_id) if g.primary_organization_id else None
        items.append(
            GrievanceListItem(
                id=g.id, code=g.code, category=g.category, locality=g.locality,
                severity_score=g.severity_score, priority=g.priority, status=g.status,
                deadline_at=g.deadline_at, sla_violated=g.sla_violated, created_at=g.created_at,
                primary_organization_name=org.name if org else None,
            )
        )
    return items


@router.get("/by-code/{code}", response_model=GrievanceOut)
def get_grievance_by_code(code: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    g = db.query(Grievance).filter(Grievance.code == code).first()
    if not g:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Complaint not found")
    _authorize_view(user, g, db)
    refresh_overdue_state(db, [g])
    return to_grievance_out(db, g)


@router.get("/{grievance_id}", response_model=GrievanceOut)
def get_grievance(grievance_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    g = db.get(Grievance, grievance_id)
    if not g:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Complaint not found")
    _authorize_view(user, g, db)
    refresh_overdue_state(db, [g])
    return to_grievance_out(db, g)


@router.get("/{grievance_id}/timeline", response_model=list[TimelineEventOut])
def get_timeline_view(grievance_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    g = db.get(Grievance, grievance_id)
    if not g:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Complaint not found")
    _authorize_view(user, g, db)
    events = get_timeline(db, grievance_id)
    return [
        TimelineEventOut(
            id=e.id, timestamp=e.timestamp, actor_type=e.actor_type, actor_name=e.actor_name,
            action=e.action, description=e.description, reason=e.reason, confidence=e.confidence,
            rule_source=e.rule_source, human_override=e.human_override, icon=e.icon,
        )
        for e in events
    ]


@router.post("/{grievance_id}/dispute", response_model=DisputeOut)
def dispute_resolution(
    grievance_id: str, payload: DisputeCreateRequest, db: Session = Depends(get_db),
    user: User = Depends(require_roles("CITIZEN")),
):
    g = db.get(Grievance, grievance_id)
    if not g:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Complaint not found")
    if g.citizen_user_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You can only dispute your own complaints")
    if g.status not in CLOSED_STATUSES:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Only a resolved complaint can be disputed")

    dispute = Dispute(id=new_id("DSP"), grievance_id=g.id, citizen_user_id=user.id, reason=payload.reason)
    db.add(dispute)
    g.status = "DISPUTED"
    db.add(g)
    db.commit()
    db.refresh(dispute)

    log_event(
        db, grievance_id=g.id, actor_type="CITIZEN", actor_id=user.id, actor_name=user.name,
        action="DISPUTED", description=f"Citizen disputed the resolution: {payload.reason}", icon="flag",
    )

    latest_review = (
        db.query(EvidenceReview).filter(EvidenceReview.grievance_id == g.id)
        .order_by(EvidenceReview.created_at.desc()).first()
    )
    outcome = run_hitl_review(
        db, grievance_id=g.id, trigger="CITIZEN_DISPUTE",
        latest_evidence_valid=latest_review.valid if latest_review else None,
        latest_evidence_relevance_score=latest_review.relevance_score if latest_review else None,
        context={"dispute_reason": payload.reason},
    )
    log_event(
        db, grievance_id=g.id, actor_type="HITL_REVIEWER", action="HITL_REVIEW_COMPLETE",
        description=f"Two independent reviewers evaluated the dispute. Outcome: {outcome.hitl_case.final_decision}.",
        icon="review",
    )

    if outcome.hitl_case.final_decision == "APPROVED":
        g.status = "RESOLVED"
        dispute.status = "CONFIRMED"
        dispute.decision_reason = "Independent review confirmed the original resolution was adequately evidenced."
    elif outcome.hitl_case.final_decision == "REJECTED":
        g.status = "REOPENED"
        dispute.status = "REOPENED"
        dispute.decision_reason = "Independent review found the resolution was not adequately evidenced. Case reopened."
    else:
        g.status = "ESCALATED"
        dispute.status = "REVIEWING"
        dispute.decision_reason = "Reviewers disagreed — escalated to the grievance supervisor for a final decision."

    dispute.resolved_at = datetime.now(timezone.utc)
    db.add_all([g, dispute])
    db.commit()
    db.refresh(dispute)

    log_event(
        db, grievance_id=g.id, actor_type="SYSTEM", action="DISPUTE_DECISION",
        description=dispute.decision_reason, human_override=True, icon="gavel",
    )

    return DisputeOut(
        id=dispute.id, grievance_id=dispute.grievance_id, reason=dispute.reason, status=dispute.status,
        decision_reason=dispute.decision_reason, created_at=dispute.created_at, resolved_at=dispute.resolved_at,
    )
