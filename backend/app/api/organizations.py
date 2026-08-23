from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.org import Organization
from app.schemas.grievance import OrganizationBrief

router = APIRouter(prefix="/api/organizations", tags=["organizations"])


@router.get("", response_model=list[OrganizationBrief])
def list_organizations(db: Session = Depends(get_db)):
    """Public — this is non-sensitive reference data (the government
    organisation directory), needed by the ministry/department picker on
    the lodge-grievance page before the citizen has signed in."""
    rows = db.query(Organization).filter(Organization.active.is_(True)).order_by(Organization.name).all()
    return [OrganizationBrief.model_validate(o) for o in rows]
