import secrets
import string
import uuid


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12].upper()}"


def short_token(length: int = 32) -> str:
    return secrets.token_urlsafe(length)


def demo_otp() -> str:
    return "".join(secrets.choice(string.digits) for _ in range(6))
