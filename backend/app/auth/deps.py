from datetime import datetime, timezone

from fastapi import Depends, HTTPException, Request, Response, status
from jose import jwt
from sqlalchemy.orm import Session

from app.auth.security import create_access_token
from app.auth.session_service import SessionInvalid, validate_and_touch_session
from app.config import get_settings
from app.db.session import get_db
from app.models.auth import User

settings = get_settings()
ACCESS_COOKIE_NAME = "cpgrams_access_token"
REFRESH_SOON_SECONDS = 90  # rotate the JWT if less than this many seconds remain


def _extract_token(request: Request) -> str | None:
    token = request.cookies.get(ACCESS_COOKIE_NAME)
    if token:
        return token
    auth_header = request.headers.get("authorization")
    if auth_header and auth_header.lower().startswith("bearer "):
        return auth_header.split(" ", 1)[1]
    return None


def get_current_user(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> User:
    token = _extract_token(request)
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")

    try:
        # Decode without enforcing exp — a stale-but-not-revoked JWT should
        # still resolve to a session lookup; the *session* is authoritative.
        claims = jwt.decode(
            token, settings.jwt_secret, algorithms=[settings.jwt_algorithm], options={"verify_exp": False}
        )
    except Exception as exc:  # noqa: BLE001 - any decode failure means reject
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid session token") from exc

    session_id = claims.get("session_id")
    user_id = claims.get("sub")
    if not session_id or not user_id:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Malformed session token")

    try:
        session = validate_and_touch_session(db, session_id)
    except SessionInvalid as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, f"Session ended: {exc.reason}") from exc

    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found")

    exp = claims.get("exp", 0)
    seconds_remaining = exp - int(datetime.now(timezone.utc).timestamp())
    if seconds_remaining < REFRESH_SOON_SECONDS:
        new_token, expires_at = create_access_token(user_id=user.id, role=user.role, session_id=session.id)
        response.set_cookie(
            ACCESS_COOKIE_NAME,
            new_token,
            httponly=True,
            secure=settings.cookie_secure,
            samesite="lax",
            expires=int((expires_at - datetime.now(timezone.utc)).total_seconds()),
        )
        session.refresh_count += 1
        db.add(session)
        db.commit()

    request.state.session_id = session.id
    return user


def require_roles(*roles: str):
    def _check(user: User = Depends(get_current_user)) -> User:
        if roles and user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"Role {user.role} cannot access this resource")
        return user

    return _check
