from datetime import datetime

from pydantic import BaseModel


class EvidenceReviewOut(BaseModel):
    id: str
    valid: bool
    relevance_score: int
    missing_requirements: list[str]
    reason: str
    confidence: float
    source: str
    created_at: datetime


class EvidenceOut(BaseModel):
    id: str
    grievance_id: str
    file_name: str
    file_type: str
    description: str | None
    created_at: datetime
    latest_review: EvidenceReviewOut | None
