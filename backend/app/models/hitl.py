from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class HitlCase(Base):
    """A human-in-the-loop review batch triggered for a grievance — e.g. a
    rejected-but-disputed evidence review, or a repeated transfer dispute."""

    __tablename__ = "hitl_cases"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    grievance_id: Mapped[str] = mapped_column(String, ForeignKey("grievances.id"), index=True)
    trigger: Mapped[str] = mapped_column(String, nullable=False)  # EVIDENCE_DISPUTE | TRANSFER_DISPUTE | CITIZEN_DISPUTE
    context_json: Mapped[str] = mapped_column(Text, default="{}")
    final_decision: Mapped[str | None] = mapped_column(String, nullable=True)  # APPROVED | REJECTED | ESCALATE
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class HitlReview(Base):
    __tablename__ = "hitl_reviews"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    hitl_case_id: Mapped[str] = mapped_column(String, ForeignKey("hitl_cases.id"), index=True)
    reviewer_officer_id: Mapped[str] = mapped_column(String, nullable=False)
    reviewer_name: Mapped[str] = mapped_column(String, nullable=False)
    decision: Mapped[str] = mapped_column(String, nullable=False)  # APPROVE | REJECT
    reason: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
