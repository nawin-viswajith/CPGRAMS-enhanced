from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.org import Officer, OfficerWorkload


def pick_officer(db: Session, *, organization_id: str, team_id: str | None, role_type: str) -> Officer | None:
    query = db.query(Officer).filter(
        Officer.organization_id == organization_id, Officer.role_type == role_type, Officer.active.is_(True)
    )
    if team_id:
        team_matches = query.filter(Officer.team_id == team_id).all()
        if team_matches:
            candidates = team_matches
        else:
            candidates = query.all()
    else:
        candidates = query.all()

    if not candidates:
        return None

    def workload_key(officer: Officer) -> int:
        wl = db.get(OfficerWorkload, officer.id)
        return wl.open_cases if wl else 0

    return min(candidates, key=workload_key)


def pick_supervisor(db: Session, officer: Officer | None, organization_id: str) -> Officer | None:
    if officer and officer.reports_to_officer_id:
        supervisor = db.get(Officer, officer.reports_to_officer_id)
        if supervisor:
            return supervisor
    return (
        db.query(Officer)
        .filter(
            Officer.organization_id == organization_id,
            Officer.role_type == "SUPERVISORY_OFFICER",
            Officer.active.is_(True),
        )
        .first()
    )


def bump_workload(db: Session, officer_id: str | None, *, critical: bool = False) -> None:
    if not officer_id:
        return
    wl = db.get(OfficerWorkload, officer_id)
    if wl is None:
        wl = OfficerWorkload(officer_id=officer_id)
        db.add(wl)
    wl.open_cases += 1
    if critical:
        wl.critical_cases += 1
    wl.last_assigned_at = datetime.now(timezone.utc)
    db.commit()


def assign_grievance_officer_and_supervisor(
    db: Session, *, organization_id: str, team_id: str | None, critical: bool = False
) -> tuple[Officer | None, Officer | None]:
    officer = pick_officer(db, organization_id=organization_id, team_id=team_id, role_type="GRIEVANCE_OFFICER")
    supervisor = pick_supervisor(db, officer, organization_id)
    if officer:
        bump_workload(db, officer.id, critical=critical)
    return officer, supervisor
