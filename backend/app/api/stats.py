from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.grievance import Grievance
from app.models.org import Officer, Organization
from app.schemas.stats import PlatformStats

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("", response_model=PlatformStats)
def platform_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(Grievance.id)).scalar() or 0
    resolved_rows = db.query(Grievance.created_at, Grievance.updated_at).filter(Grievance.status == "RESOLVED").all()
    resolved = len(resolved_rows)

    avg_hours = None
    if resolved_rows:
        total_hours = sum((updated - created).total_seconds() / 3600 for created, updated in resolved_rows)
        avg_hours = round(total_hours / len(resolved_rows), 1)

    orgs = db.query(func.count(Organization.id)).scalar() or 0
    officers = db.query(func.count(Officer.id)).scalar() or 0

    return PlatformStats(
        total_grievances=total, resolved_grievances=resolved,
        organizations_count=orgs, officers_count=officers, avg_resolution_hours=avg_hours,
    )
