from datetime import date, datetime, timezone

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    parent_organization_id: Mapped[str | None] = mapped_column(
        String, ForeignKey("organizations.id"), nullable=True
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    short_name: Mapped[str | None] = mapped_column(String, nullable=True)
    organization_type: Mapped[str] = mapped_column(String, nullable=False)
    level: Mapped[str] = mapped_column(String, nullable=False)
    jurisdiction_type: Mapped[str | None] = mapped_column(String, nullable=True)
    jurisdiction_value: Mapped[str | None] = mapped_column(String, nullable=True)
    official_website: Mapped[str | None] = mapped_column(String, nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Provenance — see docs/IGOD_DATA_INVESTIGATION.md
    source: Mapped[str] = mapped_column(String, nullable=False, default="MODELED")
    source_url: Mapped[str | None] = mapped_column(String, nullable=True)
    retrieved_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    synthetic: Mapped[bool] = mapped_column(Boolean, default=False)

    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    organization_id: Mapped[str] = mapped_column(String, ForeignKey("organizations.id"))
    parent_team_id: Mapped[str | None] = mapped_column(String, ForeignKey("teams.id"), nullable=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    team_type: Mapped[str | None] = mapped_column(String, nullable=True)
    jurisdiction: Mapped[str | None] = mapped_column(String, nullable=True)
    supervisor_officer_id: Mapped[str | None] = mapped_column(String, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class Officer(Base):
    __tablename__ = "officers"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    organization_id: Mapped[str] = mapped_column(String, ForeignKey("organizations.id"))
    team_id: Mapped[str | None] = mapped_column(String, ForeignKey("teams.id"), nullable=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    designation: Mapped[str] = mapped_column(String, nullable=False)
    role_type: Mapped[str] = mapped_column(String, nullable=False)
    employee_code: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    email: Mapped[str] = mapped_column(String, nullable=False)
    phone: Mapped[str] = mapped_column(String, nullable=False)
    reports_to_officer_id: Mapped[str | None] = mapped_column(String, ForeignKey("officers.id"), nullable=True)
    jurisdiction: Mapped[str | None] = mapped_column(String, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    source: Mapped[str] = mapped_column(String, default="synthetic_demo_data")
    synthetic: Mapped[bool] = mapped_column(Boolean, default=True)


class OfficerWorkload(Base):
    __tablename__ = "officer_workload"

    officer_id: Mapped[str] = mapped_column(String, ForeignKey("officers.id"), primary_key=True)
    open_cases: Mapped[int] = mapped_column(Integer, default=0)
    critical_cases: Mapped[int] = mapped_column(Integer, default=0)
    overdue_cases: Mapped[int] = mapped_column(Integer, default=0)
    average_resolution_hours: Mapped[float] = mapped_column(Float, default=48.0)
    last_assigned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    current_capacity: Mapped[int] = mapped_column(Integer, default=25)
    availability_status: Mapped[str] = mapped_column(String, default="AVAILABLE")


class Jurisdiction(Base):
    __tablename__ = "jurisdictions"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    type: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    state: Mapped[str | None] = mapped_column(String, nullable=True)
    district: Mapped[str | None] = mapped_column(String, nullable=True)
    locality: Mapped[str | None] = mapped_column(String, nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String, nullable=True)
    parent_jurisdiction_id: Mapped[str | None] = mapped_column(
        String, ForeignKey("jurisdictions.id"), nullable=True
    )
    organization_id: Mapped[str | None] = mapped_column(String, ForeignKey("organizations.id"), nullable=True)


class ResponsibilityRule(Base):
    __tablename__ = "responsibility_rules"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    grievance_category: Mapped[str] = mapped_column(String, nullable=False, index=True)
    sub_category: Mapped[str | None] = mapped_column(String, nullable=True)
    keywords_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")

    primary_organization_id: Mapped[str] = mapped_column(String, ForeignKey("organizations.id"))
    secondary_organization_id: Mapped[str | None] = mapped_column(
        String, ForeignKey("organizations.id"), nullable=True
    )
    primary_team_id: Mapped[str | None] = mapped_column(String, ForeignKey("teams.id"), nullable=True)

    jurisdiction_type: Mapped[str] = mapped_column(String, default="ANY")
    jurisdiction_value: Mapped[str | None] = mapped_column(String, nullable=True)

    responsibility_type: Mapped[str] = mapped_column(String, default="PRIMARY")
    transfer_allowed: Mapped[bool] = mapped_column(Boolean, default=True)
    transfer_conditions: Mapped[str | None] = mapped_column(Text, nullable=True)
    required_evidence_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    default_sla_hours: Mapped[int] = mapped_column(Integer, default=72)

    source: Mapped[str] = mapped_column(String, default="PROTOTYPE_REGISTRY")
    source_url: Mapped[str | None] = mapped_column(String, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, default=0.9)
    effective_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    effective_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
