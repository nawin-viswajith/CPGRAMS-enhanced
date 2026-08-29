"""Structured, validated shapes that any AI node MUST return. Never consume
free-form LLM text where a workflow decision is required — see PROMPT.md #10/#31."""

from pydantic import BaseModel, Field


class GrievanceValidityResult(BaseModel):
    valid: bool
    # VALID | SPAM_OR_FRIVOLOUS | OUT_OF_SCOPE_RTI | OUT_OF_SCOPE_SUBJUDICE |
    # OUT_OF_SCOPE_RELIGIOUS | OUT_OF_SCOPE_SERVICE_MATTER | OUT_OF_SCOPE_SUGGESTION |
    # OUT_OF_SCOPE_SOVEREIGNTY
    category: str = "VALID"
    reason: str = ""
    confidence: float = 0.5
    source: str = "HEURISTIC"


class ClassificationResult(BaseModel):
    category: str
    sub_category: str | None = None
    entities: list[str] = Field(default_factory=list)
    candidate_categories: list[str] = Field(default_factory=list)
    confidence: float = 0.5
    source: str = "HEURISTIC"  # HEURISTIC | LLM
    missing_information: list[str] = Field(default_factory=list)


class ResponsibilityResult(BaseModel):
    matched: bool
    rule_id: str | None = None
    primary_organization_id: str | None = None
    primary_team_id: str | None = None
    secondary_organization_id: str | None = None
    responsibility_type: str | None = None
    reason: str
    confident: bool = True
    required_evidence: list[str] = Field(default_factory=list)
    default_sla_hours: int = 120


class EvidenceVerificationResult(BaseModel):
    valid: bool
    relevance_score: int = Field(ge=0, le=100)
    missing_requirements: list[str] = Field(default_factory=list)
    reason: str
    confidence: float = 0.5
    source: str = "HEURISTIC"


class TransferValidationResult(BaseModel):
    approved: bool
    confidence: float = 0.5
    missing_requirements: list[str] = Field(default_factory=list)
    reason: str
    source: str = "HEURISTIC"
