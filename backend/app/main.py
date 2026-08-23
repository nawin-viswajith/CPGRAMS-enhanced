import logging
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, chat, evidence, grievances, officers, organizations, stats, transfer
from app.config import get_settings
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.logging_config import configure_logging
from app.seed.seed_data import seed_all

configure_logging()
settings = get_settings()
logger = logging.getLogger("app.request")

app = FastAPI(title="CPGRAMS Enhanced — Citizen-First Grievance Accountability Platform", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Application-level request log — independent of uvicorn's own access
    log — so there's a single greppable trail of every request the server
    process handled, including which client IP made it."""
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000, 1)
    client_ip = request.headers.get("x-forwarded-for", "").split(",")[0].strip() or (
        request.client.host if request.client else "unknown"
    )
    logger.info(
        "%s %s -> %s (%sms) ip=%s", request.method, request.url.path, response.status_code, duration_ms, client_ip,
    )
    return response


app.include_router(auth.router)
app.include_router(grievances.router)
app.include_router(evidence.router)
app.include_router(transfer.router)
app.include_router(officers.router)
app.include_router(organizations.router)
app.include_router(chat.router)
app.include_router(stats.router)


@app.on_event("startup")
def on_startup() -> None:
    import app.models  # noqa: F401 - ensure all models are registered before create_all

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        result = seed_all(db)
        logging.getLogger(__name__).info("Seed status: %s", result.get("status"))
    finally:
        db.close()


@app.get("/api/health")
def health():
    return {"status": "ok", "ai_enabled": settings.ai_enabled}
