"""Deterministic responsibility lookup. This NEVER calls an LLM — the
registry is the single source of truth for who owns a category of
grievance (PROMPT.md #14, #22): 'If no responsibility mapping exists, DO
NOT HALLUCINATE. Flag uncertainty. Route to manual verification.'"""

import json

from sqlalchemy.orm import Session

from app.models.org import ResponsibilityRule
from app.schemas.ai import ResponsibilityResult


def resolve_responsibility(db: Session, *, category: str | None) -> ResponsibilityResult:
    if not category or category == "UNCLASSIFIED":
        return ResponsibilityResult(
            matched=False,
            reason="The complaint could not be classified into a known category, so responsibility cannot "
            "be determined automatically. This case is routed for manual verification.",
            confident=False,
            default_sla_hours=120,
        )

    rule = (
        db.query(ResponsibilityRule)
        .filter(ResponsibilityRule.grievance_category == category, ResponsibilityRule.active.is_(True))
        .first()
    )
    if rule is None:
        return ResponsibilityResult(
            matched=False,
            reason=f"No responsibility mapping exists for category '{category}' in the registry. "
            "Flagging for manual verification rather than guessing an owner.",
            confident=False,
            default_sla_hours=120,
        )

    return ResponsibilityResult(
        matched=True,
        rule_id=rule.id,
        primary_organization_id=rule.primary_organization_id,
        primary_team_id=rule.primary_team_id,
        secondary_organization_id=rule.secondary_organization_id,
        responsibility_type=rule.responsibility_type,
        reason=(
            f"Category '{category}' matched the responsibility registry "
            f"(source: {rule.source}, confidence {rule.confidence:.0%}). "
            f"The jurisdiction/category combination identifies the primary owner below."
        ),
        confident=rule.confidence >= 0.7,
        required_evidence=json.loads(rule.required_evidence_json),
        default_sla_hours=rule.default_sla_hours,
    )
