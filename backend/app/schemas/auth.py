from pydantic import BaseModel


class DemoLoginRequest(BaseModel):
    persona: str  # CITIZEN | OFFICER | SUPERVISOR | VERIFICATION_AGENT


class OtpRequestRequest(BaseModel):
    mobile: str


class OtpRequestResponse(BaseModel):
    mobile: str
    demo_otp: str  # returned directly since there is no real SMS gateway in the PoC
    message: str


class OtpVerifyRequest(BaseModel):
    mobile: str
    otp: str
    name: str | None = None


class UserOut(BaseModel):
    id: str
    role: str
    name: str
    mobile: str | None = None
    is_demo: bool

    class Config:
        from_attributes = True


class MeResponse(BaseModel):
    user: UserOut
    officer_id: str | None = None
    organization_id: str | None = None
    session_expires_in_seconds: int
