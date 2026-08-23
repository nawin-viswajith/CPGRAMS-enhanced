import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.auth.deps import ACCESS_COOKIE_NAME, get_current_user
from app.auth.security import create_access_token
from app.auth.session_service import create_session, get_session, revoke_session
from app.config import get_settings
from app.db.session import get_db
from app.models.auth import User
from app.models.org import Officer
from app.schemas.auth import (
    DemoLoginRequest, MeResponse, OtpRequestRequest, OtpRequestResponse,
    OtpVerifyRequest, UserOut,
)
from app.services.geolocation import get_client_ip, resolve_ip_location
from app.utils.ids import new_id

router = APIRouter(prefix="/api/auth", tags=["auth"])
settings = get_settings()
logger = logging.getLogger("app.auth")

DEMO_OTP = "123456"

PERSONA_TO_USER_ID = {
    "CITIZEN": "USER-DEMO-CITIZEN",
    "GRIEVANCE_OFFICER": "USER-DEMO-OFFICER",
    "SUPERVISOR": "USER-DEMO-SUPERVISOR",
    "VERIFICATION_AGENT": "USER-DEMO-VERIFIER",
}


def _issue_session_cookie(db: Session, user: User, response: Response, request: Request) -> str:
    ip = get_client_ip(request)
    location = resolve_ip_location(ip)
    session = create_session(
        db, user, login_ip=ip if ip != "unknown" else None,
        login_location=location.display if location else None,
    )
    token, expires_at = create_access_token(user_id=user.id, role=user.role, session_id=session.id)
    response.set_cookie(
        ACCESS_COOKIE_NAME, token, httponly=True, secure=settings.cookie_secure, samesite="lax",
        expires=int((expires_at - datetime.now(timezone.utc)).total_seconds()),
    )
    logger.info(
        "login user_id=%s role=%s ip=%s location=%s session_id=%s",
        user.id, user.role, ip, location.display if location else "unknown", session.id,
    )
    return session.id


def _me_response(db: Session, user: User, session_id: str | None) -> MeResponse:
    officer = db.query(Officer).filter(Officer.user_id == user.id).first()
    seconds_left = settings.idle_session_timeout_minutes * 60
    if session_id:
        session = get_session(db, session_id)
        if session:
            idle = session.idle_expires_at
            idle = idle if idle.tzinfo else idle.replace(tzinfo=timezone.utc)
            seconds_left = max(0, int((idle - datetime.now(timezone.utc)).total_seconds()))
    return MeResponse(
        user=UserOut.model_validate(user),
        officer_id=officer.id if officer else None,
        organization_id=officer.organization_id if officer else None,
        session_expires_in_seconds=seconds_left,
    )


@router.post("/demo-login", response_model=MeResponse)
def demo_login(payload: DemoLoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    user_id = PERSONA_TO_USER_ID.get(payload.persona)
    if not user_id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Unknown demo persona")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, "Demo data not seeded yet — call POST /api/admin/seed first"
        )
    session_id = _issue_session_cookie(db, user, response, request)
    return _me_response(db, user, session_id)


@router.post("/otp/request", response_model=OtpRequestResponse)
def request_otp(payload: OtpRequestRequest):
    return OtpRequestResponse(
        mobile=payload.mobile, demo_otp=DEMO_OTP,
        message="This is a hackathon PoC — no real SMS is sent. Use the OTP shown here.",
    )


@router.post("/otp/verify", response_model=MeResponse)
def verify_otp(payload: OtpVerifyRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    if payload.otp != DEMO_OTP:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Incorrect OTP")

    user = db.query(User).filter(User.mobile == payload.mobile).first()
    if not user:
        user = User(id=new_id("USER"), role="CITIZEN", name=payload.name or "Citizen", mobile=payload.mobile, is_demo=True)
        db.add(user)
        db.commit()

    session_id = _issue_session_cookie(db, user, response, request)
    return _me_response(db, user, session_id)


@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    session_id = getattr(request.state, "session_id", None)
    token = request.cookies.get(ACCESS_COOKIE_NAME)
    if not session_id and token:
        from jose import jwt

        try:
            claims = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm], options={"verify_exp": False})
            session_id = claims.get("session_id")
        except Exception:  # noqa: BLE001
            session_id = None
    if session_id:
        revoke_session(db, session_id)
    response.delete_cookie(ACCESS_COOKIE_NAME)
    return {"status": "logged_out"}


@router.get("/me", response_model=MeResponse)
def me(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _me_response(db, user, getattr(request.state, "session_id", None))
