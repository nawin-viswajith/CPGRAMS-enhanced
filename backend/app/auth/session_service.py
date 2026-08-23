from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.auth import User, UserSession
from app.utils.ids import new_id

settings = get_settings()


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def create_session(
    db: Session, user: User, *, login_ip: str | None = None, login_location: str | None = None
) -> UserSession:
    now = _utcnow()
    session = UserSession(
        id=new_id("SESS"),
        user_id=user.id,
        created_at=now,
        last_activity_at=now,
        idle_expires_at=now + timedelta(minutes=settings.idle_session_timeout_minutes),
        absolute_expires_at=now + timedelta(hours=settings.absolute_session_lifetime_hours),
        revoked=False,
        refresh_count=0,
        login_ip=login_ip,
        login_location=login_location,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def get_session(db: Session, session_id: str) -> UserSession | None:
    return db.get(UserSession, session_id)


class SessionInvalid(Exception):
    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(reason)


def validate_and_touch_session(db: Session, session_id: str) -> UserSession:
    """Sliding-activity check. Raises SessionInvalid if the session cannot
    continue; otherwise extends the idle window and returns the session."""
    session = get_session(db, session_id)
    if session is None:
        raise SessionInvalid("session_not_found")
    if session.revoked:
        raise SessionInvalid("session_revoked")

    now = _utcnow()
    if now > _aware(session.absolute_expires_at):
        raise SessionInvalid("session_expired_absolute")
    if now > _aware(session.idle_expires_at):
        raise SessionInvalid("session_expired_idle")

    session.last_activity_at = now
    session.idle_expires_at = min(
        now + timedelta(minutes=settings.idle_session_timeout_minutes),
        _aware(session.absolute_expires_at),
    )
    db.add(session)
    db.commit()
    return session


def revoke_session(db: Session, session_id: str) -> None:
    session = get_session(db, session_id)
    if session:
        session.revoked = True
        db.add(session)
        db.commit()


def _aware(dt: datetime) -> datetime:
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
