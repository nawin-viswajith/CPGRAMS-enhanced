from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Grievance(Base):
    __tablename__ = "grievances"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    code: Mapped[str] = mapped_column(String, nullable=False, unique=True, index=True)

    citizen_user_id: Mapped[str] = mapped_column(String, nullable=False, index=True)
    sensitive_mode: Mapped[bool] = mapped_column(Boolean, default=False)

    # Best-effort IP/location metadata about where the submission originated
    # — analytics/abuse-signal only, never shown as a "we tracked you" claim,
    # and never blocks submission if unavailable. See app/services/geolocation.py.
    submission_ip: Mapped[str | None] = mapped_column(String, nullable=True)
    submission_location: Mapped[str | None] = mapped_column(String, nullable=True)

    citizen_text: Mapped[str] = mapped_column(Text, nullable=False)
    original_language: Mapped[str] = mapped_column(String, default="en")
    input_mode: Mapped[str] = mapped_column(String, default="text")  # text | voice

    state: Mapped[str | None] = mapped_column(String, nullable=True)
    district: Mapped[str | None] = mapped_column(String, nullable=True)
    locality: Mapped[str | None] = mapped_column(String, nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String, nullable=True)

    category: Mapped[str | None] = mapped_column(String, nullable=True)
    sub_category: Mapped[str | None] = mapped_column(String, nullable=True)
    entities_json: Mapped[str] = mapped_column(Text, default="[]")
    classification_confidence: Mapped[float | None] = mapped_column(nullable=True)
    classification_source: Mapped[str] = mapped_column(String, default="HEURISTIC")

    responsibility_rule_id: Mapped[str | None] = mapped_column(String, nullable=True)
    primary_organization_id: Mapped[str | None] = mapped_column(String, nullable=True)
    primary_team_id: Mapped[str | None] = mapped_column(String, nullable=True)
    supporting_organization_ids_json: Mapped[str] = mapped_column(Text, default="[]")
    responsibility_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    responsibility_confident: Mapped[bool] = mapped_column(Boolean, default=True)

    severity_score: Mapped[int] = mapped_column(Integer, default=0)
    severity_breakdown_json: Mapped[str] = mapped_column(Text, default="[]")
    priority: Mapped[str] = mapped_column(String, default="NORMAL")

    sla_hours: Mapped[int] = mapped_column(Integer, default=120)
    deadline_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    sla_violated: Mapped[bool] = mapped_column(Boolean, default=False)

    assigned_officer_id: Mapped[str | None] = mapped_column(String, nullable=True)
    supervisor_officer_id: Mapped[str | None] = mapped_column(String, nullable=True)

    status: Mapped[str] = mapped_column(String, default="SUBMITTED", index=True)

    transfer_attempt_count: Mapped[int] = mapped_column(Integer, default=0)

    parent_grievance_id: Mapped[str | None] = mapped_column(
        String, ForeignKey("grievances.id"), nullable=True
    )
    dependency_type: Mapped[str | None] = mapped_column(String, nullable=True)

    resolution_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)


class GrievanceAssignment(Base):
    __tablename__ = "grievance_assignments"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    grievance_id: Mapped[str] = mapped_column(String, ForeignKey("grievances.id"), index=True)
    organization_id: Mapped[str] = mapped_column(String, nullable=False)
    team_id: Mapped[str | None] = mapped_column(String, nullable=True)
    assigned_officer_id: Mapped[str | None] = mapped_column(String, nullable=True)
    supervisor_officer_id: Mapped[str | None] = mapped_column(String, nullable=True)
    assignment_type: Mapped[str] = mapped_column(String, default="PRIMARY")
    assigned_by: Mapped[str] = mapped_column(String, default="SYSTEM")
    assigned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    deadline_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String, default="ACTIVE")
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
