import json
import re
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.ai.evidence_verifier import verify_evidence
from app.auth.deps import require_roles
from app.config import get_settings
from app.db.session import get_db
from app.models.auth import User
from app.models.evidence import Evidence, EvidenceReview
from app.models.grievance import Grievance
from app.models.org import ResponsibilityRule
from app.schemas.evidence import EvidenceOut, EvidenceReviewOut
from app.services.audit import log_event
from app.utils.ids import new_id

router = APIRouter(prefix="/api/grievances", tags=["evidence"])
settings = get_settings()

OFFICER_ROLES = ("GRIEVANCE_OFFICER", "SUPERVISOR")


def _safe_filename(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", name)[:120]


def _review_to_out(review: EvidenceReview) -> EvidenceReviewOut:
    return EvidenceReviewOut(
        id=review.id, valid=review.valid, relevance_score=review.relevance_score,
        missing_requirements=json.loads(review.missing_requirements_json or "[]"),
        reason=review.reason, confidence=review.confidence, source=review.source,
        created_at=review.created_at,
    )


@router.post("/{grievance_id}/evidence", response_model=EvidenceOut)
async def upload_evidence(
    grievance_id: str,
    file: UploadFile = File(...),
    description: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(*OFFICER_ROLES)),
):
    g = db.get(Grievance, grievance_id)
    if not g:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Complaint not found")

    grievance_dir = settings.upload_dir / grievance_id
    grievance_dir.mkdir(parents=True, exist_ok=True)
    safe_name = _safe_filename(file.filename or "evidence")
    dest_path = grievance_dir / f"{new_id('FILE')}_{safe_name}"
    content = await file.read()
    dest_path.write_bytes(content)

    evidence = Evidence(
        id=new_id("EVD"), grievance_id=grievance_id, uploaded_by_officer_id=user.id,
        file_name=safe_name, file_path=str(dest_path), file_type=file.content_type or "application/octet-stream",
        file_size_bytes=len(content), description=description,
    )
    db.add(evidence)
    g.status = "EVIDENCE_SUBMITTED"
    db.add(g)
    db.commit()
    db.refresh(evidence)

    log_event(
        db, grievance_id=grievance_id, actor_type="OFFICER", actor_id=user.id, actor_name=user.name,
        action="EVIDENCE_SUBMITTED", description=f"Evidence submitted: '{safe_name}'.", icon="paperclip",
    )

    required_evidence: list[str] = []
    if g.responsibility_rule_id:
        rule = db.get(ResponsibilityRule, g.responsibility_rule_id)
        if rule:
            required_evidence = json.loads(rule.required_evidence_json or "[]")

    result = verify_evidence(
        complaint_text=g.citizen_text, category=g.category, required_evidence=required_evidence,
        file_name=safe_name, file_path=str(dest_path), file_type=evidence.file_type, description=description,
    )

    review = EvidenceReview(
        id=new_id("EREV"), evidence_id=evidence.id, grievance_id=grievance_id, reviewer_type="AI",
        valid=result.valid, relevance_score=result.relevance_score,
        missing_requirements_json=json.dumps(result.missing_requirements), reason=result.reason,
        confidence=result.confidence, source=result.source,
    )
    db.add(review)

    if result.valid:
        g.status = "RESOLVED"
        g.resolution_summary = description or "Evidence verified by the AI Resolution Verifier."
        db.add(g)
        db.commit()
        log_event(
            db, grievance_id=grievance_id, actor_type="AI", action="EVIDENCE_VERIFIED",
            description=f"Evidence verified (relevance {result.relevance_score}/100). {result.reason}",
            confidence=result.confidence, rule_source=result.source, icon="check",
        )
        log_event(
            db, grievance_id=grievance_id, actor_type="SYSTEM", action="RESOLVED",
            description="Complaint marked resolved — verified evidence is on file.", icon="resolved",
        )
    else:
        g.status = "ACTION_IN_PROGRESS"
        db.add(g)
        db.commit()
        missing = ", ".join(result.missing_requirements) if result.missing_requirements else "none specified"
        log_event(
            db, grievance_id=grievance_id, actor_type="AI", action="EVIDENCE_REJECTED",
            description=f"❌ Resolution not verified (relevance {result.relevance_score}/100). {result.reason} "
            f"Missing: {missing}.",
            confidence=result.confidence, rule_source=result.source, icon="cross",
        )

    db.refresh(evidence)
    return EvidenceOut(
        id=evidence.id, grievance_id=grievance_id, file_name=evidence.file_name, file_type=evidence.file_type,
        description=evidence.description, created_at=evidence.created_at, latest_review=_review_to_out(review),
    )


@router.get("/{grievance_id}/evidence", response_model=list[EvidenceOut])
def list_evidence(grievance_id: str, db: Session = Depends(get_db)):
    rows = (
        db.query(Evidence).filter(Evidence.grievance_id == grievance_id)
        .order_by(Evidence.created_at.asc()).all()
    )
    out = []
    for e in rows:
        latest = (
            db.query(EvidenceReview).filter(EvidenceReview.evidence_id == e.id)
            .order_by(EvidenceReview.created_at.desc()).first()
        )
        out.append(
            EvidenceOut(
                id=e.id, grievance_id=grievance_id, file_name=e.file_name, file_type=e.file_type,
                description=e.description, created_at=e.created_at,
                latest_review=_review_to_out(latest) if latest else None,
            )
        )
    return out
