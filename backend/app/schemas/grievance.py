from datetime import datetime

from pydantic import BaseModel, Field


class GrievanceCreateRequest(BaseModel):
    citizen_text: str = Field(min_length=10)
    original_language: str = "en"
    input_mode: str = "text"  # text | voice
    state: str | None = "Tamil Nadu"
    district: str | None = None
    locality: str | None = None
    postal_code: str | None = None
    sensitive_mode: bool = False


class WhyPanel(BaseModel):
    who: str
    who_reason: list[str]
    when_hours: int
    when_reason: list[str]
    proof_status: str
    proof_reason: str | None = None
    what_if_not: list[str]


class OrganizationBrief(BaseModel):
    id: str
    name: str
    short_name: str | None = None
    parent_organization_id: str | None = None
    organization_type: str
    level: str | None = None
    official_website: str | None = None
    source: str | None = None
    synthetic: bool = False

    class Config:
        from_attributes = True


class OfficerBrief(BaseModel):
    id: str
    name: str
    designation: str
    role_type: str
    organization_id: str

    class Config:
        from_attributes = True


class GrievanceOut(BaseModel):
    id: str
    code: str
    citizen_text: str
    original_language: str
    input_mode: str
    sensitive_mode: bool

    state: str | None
    district: str | None
    locality: str | None

    category: str | None
    sub_category: str | None
    entities: list[str]
    classification_confidence: float | None
    classification_source: str

    primary_organization: OrganizationBrief | None
    supporting_organizations: list[OrganizationBrief]
    responsibility_reason: str | None
    responsibility_confident: bool
    required_evidence: list[str]
    transfer_allowed: bool

    severity_score: int
    severity_breakdown: list[dict]
    priority: str

    sla_hours: int
    deadline_at: datetime | None
    sla_violated: bool
    time_remaining_seconds: int | None

    assigned_officer: OfficerBrief | None
    supervisor_officer: OfficerBrief | None

    status: str
    transfer_attempt_count: int
    resolution_summary: str | None

    parent_grievance_id: str | None
    dependency_type: str | None

    created_at: datetime
    updated_at: datetime


class GrievanceListItem(BaseModel):
    id: str
    code: str
    category: str | None
    locality: str | None
    severity_score: int
    priority: str
    status: str
    deadline_at: datetime | None
    sla_violated: bool
    created_at: datetime
    primary_organization_name: str | None


class TimelineEventOut(BaseModel):
    id: str
    timestamp: datetime
    actor_type: str
    actor_name: str | None
    action: str
    description: str
    reason: str | None
    confidence: float | None
    rule_source: str | None
    human_override: bool
    icon: str


class DisputeCreateRequest(BaseModel):
    reason: str = Field(min_length=5)


class DisputeOut(BaseModel):
    id: str
    grievance_id: str
    reason: str
    status: str
    decision_reason: str | None
    created_at: datetime
    resolved_at: datetime | None
