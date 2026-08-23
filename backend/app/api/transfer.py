import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.deps import require_roles
from app.db.session import get_db
from app.models.auth import User
from app.models.grievance import Grievance
from app.models.org import Organization, ResponsibilityRule
from app.models.transfer import TransferRequest
from app.schemas.transfer import TransferCreateRequest, TransferOut
from app.services.assignment import assign_grievance_officer_and_supervisor
from app.services.audit import log_event
from app.services.transfer_gate import escalation_level, evaluate_transfer
from app.utils.ids import new_id

router = APIRouter(prefix="/api/grievances", tags=["transfer"])
OFFICER_ROLES = ("GRIEVANCE_OFFICER", "SUPERVISOR")


def _transfer_to_out(t: TransferRequest) -> TransferOut:
    return TransferOut(
        id=t.id, grievance_id=t.grievance_id, from_organization_id=t.from_organization_id,
        to_organization_id=t.to_organization_id, reason=t.reason, status=t.status,
        attempt_number=t.attempt_number, block_reason=t.block_reason,
        ai_result=json.loads(t.ai_result_json or "{}"), created_at=t.created_at, decided_at=t.decided_at,
    )


@router.post("/{grievance_id}/transfer", response_model=TransferOut)
def request_transfer(
    grievance_id: str, payload: TransferCreateRequest, db: Session = Depends(get_db),
    user: User = Depends(require_roles(*OFFICER_ROLES)),
):
    g = db.get(Grievance, grievance_id)
    if not g:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Complaint not found")
    if not g.primary_organization_id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "This complaint has no confirmed responsible organisation yet")

    rule = db.get(ResponsibilityRule, g.responsibility_rule_id) if g.responsibility_rule_id else None
    attempt_number = db.query(TransferRequest).filter(TransferRequest.grievance_id == grievance_id).count() + 1

    gate_result = evaluate_transfer(
        rule=rule, current_organization_id=g.primary_organization_id, to_organization_id=payload.to_organization_id,
        checklist=payload.checklist, reason_text=payload.reason,
    )

    transfer = TransferRequest(
        id=new_id("TRF"), grievance_id=grievance_id, from_organization_id=g.primary_organization_id,
        to_organization_id=payload.to_organization_id, requested_by_officer_id=user.id, reason=payload.reason,
        checklist_json=payload.checklist.model_dump_json(),
        ai_result_json=json.dumps({
            "approved": gate_result.approved, "reason": gate_result.reason,
            "missing_requirements": gate_result.missing_requirements,
        }),
        status="APPROVED" if gate_result.approved else "BLOCKED",
        attempt_number=attempt_number,
        block_reason=None if gate_result.approved else gate_result.reason,
    )
    db.add(transfer)

    g.transfer_attempt_count = attempt_number
    to_org = db.get(Organization, payload.to_organization_id)

    log_event(
        db, grievance_id=grievance_id, actor_type="OFFICER", actor_id=user.id, actor_name=user.name,
        action="TRANSFER_REQUESTED",
        description=f"Transfer requested to {to_org.name if to_org else payload.to_organization_id}. Reason: {payload.reason}",
        icon="transfer",
    )

    if gate_result.approved:
        g.primary_organization_id = payload.to_organization_id
        officer, supervisor = assign_grievance_officer_and_supervisor(
            db, organization_id=payload.to_organization_id, team_id=None,
            critical=g.priority in ("CRITICAL", "HIGH"),
        )
        g.assigned_officer_id = officer.id if officer else None
        g.supervisor_officer_id = supervisor.id if supervisor else None
        g.status = "ACTION_PENDING"
        transfer.decided_at = None
        log_event(
            db, grievance_id=grievance_id, actor_type="AI", action="TRANSFER_APPROVED",
            description=f"✓ Transfer approved. {gate_result.reason}", rule_source="transfer_gate", icon="check",
        )
    else:
        g.status = "ACTION_PENDING"
        log_event(
            db, grievance_id=grievance_id, actor_type="AI", action="TRANSFER_BLOCKED",
            description=f"❌ TRANSFER BLOCKED. {gate_result.reason}"
            + (f" Missing: {', '.join(gate_result.missing_requirements)}." if gate_result.missing_requirements else ""),
            rule_source="transfer_gate", icon="cross",
        )

    level = escalation_level(attempt_number)
    if level == "WARNING":
        log_event(
            db, grievance_id=grievance_id, actor_type="SYSTEM", action="TRANSFER_WARNING",
            description=f"This is transfer attempt #{attempt_number} for this complaint — repeated transfer attempts are being tracked.",
            icon="alert",
        )
    elif level == "VERIFICATION_AGENT":
        log_event(
            db, grievance_id=grievance_id, actor_type="SYSTEM", action="TRANSFER_ESCALATED",
            description=f"Transfer attempt #{attempt_number} exceeds the repeated-transfer threshold — "
            "escalated to the Verification Agent for review.",
            icon="escalate",
        )

    db.add(g)
    db.commit()
    db.refresh(transfer)
    return _transfer_to_out(transfer)


@router.get("/{grievance_id}/transfers", response_model=list[TransferOut])
def list_transfers(grievance_id: str, db: Session = Depends(get_db)):
    rows = (
        db.query(TransferRequest).filter(TransferRequest.grievance_id == grievance_id)
        .order_by(TransferRequest.created_at.asc()).all()
    )
    return [_transfer_to_out(t) for t in rows]
