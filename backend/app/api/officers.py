from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.deps import require_roles
from app.db.session import get_db
from app.models.auth import User
from app.models.dispute import Dispute
from app.models.grievance import Grievance
from app.models.org import Officer, Organization
from app.models.transfer import TransferRequest
from app.schemas.grievance import GrievanceListItem
from app.schemas.officer import OfficerDashboardOut

router = APIRouter(prefix="/api/officer", tags=["officer"])
OFFICER_ROLES = ("GRIEVANCE_OFFICER", "SUPERVISOR", "VERIFICATION_AGENT")


@router.get("/dashboard", response_model=OfficerDashboardOut)
def officer_dashboard(db: Session = Depends(get_db), user: User = Depends(require_roles(*OFFICER_ROLES))):
    officer = db.query(Officer).filter(Officer.user_id == user.id).first()

    query = db.query(Grievance)
    if officer and user.role == "GRIEVANCE_OFFICER":
        query = query.filter(Grievance.assigned_officer_id == officer.id)
    elif officer and user.role == "SUPERVISOR":
        query = query.filter(Grievance.supervisor_officer_id == officer.id)
    # VERIFICATION_AGENT sees the full queue for transfer/evidence oversight

    open_statuses = [
        "SUBMITTED", "ROUTED", "ASSIGNED", "ACTION_PENDING", "ACTION_IN_PROGRESS",
        "TRANSFER_REQUESTED", "TRANSFER_BLOCKED", "EVIDENCE_SUBMITTED", "EVIDENCE_REVIEW",
        "HITL_REVIEW", "DISPUTED", "REOPENED", "ESCALATED",
    ]
    rows = query.filter(Grievance.status.in_(open_statuses)).order_by(Grievance.created_at.desc()).all()

    now = datetime.now(timezone.utc)
    today_end = now.replace(hour=23, minute=59, second=59)

    def aware(dt):
        return dt if (dt is None or dt.tzinfo) else dt.replace(tzinfo=timezone.utc)

    critical = sum(1 for g in rows if g.priority == "CRITICAL")
    due_today = sum(1 for g in rows if g.deadline_at and now <= aware(g.deadline_at) <= today_end)
    overdue = sum(1 for g in rows if g.deadline_at and aware(g.deadline_at) < now)

    grievance_ids = [g.id for g in rows]
    transfer_requests = (
        db.query(TransferRequest)
        .filter(TransferRequest.grievance_id.in_(grievance_ids), TransferRequest.status == "PENDING")
        .count()
        if grievance_ids else 0
    )
    disputes_open = (
        db.query(Dispute).filter(Dispute.grievance_id.in_(grievance_ids), Dispute.status == "OPEN").count()
        if grievance_ids else 0
    )
    evidence_awaiting = sum(1 for g in rows if g.status == "EVIDENCE_REVIEW")

    cases = []
    for g in rows[:50]:
        org = db.get(Organization, g.primary_organization_id) if g.primary_organization_id else None
        cases.append(
            GrievanceListItem(
                id=g.id, code=g.code, category=g.category, locality=g.locality,
                severity_score=g.severity_score, priority=g.priority, status=g.status,
                deadline_at=g.deadline_at, created_at=g.created_at,
                primary_organization_name=org.name if org else None,
            )
        )

    return OfficerDashboardOut(
        critical=critical, due_today=due_today, overdue=overdue, transfer_requests=transfer_requests,
        evidence_awaiting_review=evidence_awaiting, disputes_open=disputes_open, cases=cases,
    )
