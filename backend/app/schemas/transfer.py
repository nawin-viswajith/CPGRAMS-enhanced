from datetime import datetime

from pydantic import BaseModel


class TransferChecklist(BaseModel):
    current_org_confirmed_non_responsible: bool = False
    target_org_confirmed_responsible: bool = False
    jurisdiction_matches: bool = False
    reason_provided: bool = False
    supporting_evidence_provided: bool = False


class TransferCreateRequest(BaseModel):
    to_organization_id: str
    reason: str
    checklist: TransferChecklist


class TransferOut(BaseModel):
    id: str
    grievance_id: str
    from_organization_id: str
    to_organization_id: str
    reason: str
    status: str
    attempt_number: int
    block_reason: str | None
    ai_result: dict
    created_at: datetime
    decided_at: datetime | None


class HitlReviewOut(BaseModel):
    reviewer_name: str
    decision: str
    reason: str
    created_at: datetime


class HitlCaseOut(BaseModel):
    id: str
    grievance_id: str
    trigger: str
    final_decision: str | None
    reviews: list[HitlReviewOut]
    created_at: datetime
    resolved_at: datetime | None
