from pydantic import BaseModel

from app.schemas.grievance import GrievanceListItem


class OfficerDashboardOut(BaseModel):
    critical: int
    due_today: int
    overdue: int
    transfer_requests: int
    evidence_awaiting_review: int
    disputes_open: int
    cases: list[GrievanceListItem]
