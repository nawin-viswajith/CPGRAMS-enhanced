"""Complaint understanding / classification. AI recommends a category from
the KNOWN registry — it never invents one (PROMPT.md #9, #14: 'AI must
retrieve, not invent'). The heuristic fallback matches against the exact
keyword lists stored in the responsibility registry, so even without an
LLM key the system is rule-grounded, not guessing."""

import json

from sqlalchemy.orm import Session

from app.ai.llm_client import LLMUnavailable, structured_call
from app.config import get_settings
from app.models.org import ResponsibilityRule
from app.schemas.ai import ClassificationResult


def _active_rules(db: Session) -> list[ResponsibilityRule]:
    return db.query(ResponsibilityRule).filter(ResponsibilityRule.active.is_(True)).all()


def _heuristic_classify(db: Session, text: str) -> ClassificationResult:
    text_lower = text.lower()
    rules = _active_rules(db)

    best_rule: ResponsibilityRule | None = None
    best_matches: list[str] = []
    ranked: list[tuple[ResponsibilityRule, list[str]]] = []

    for rule in rules:
        keywords = json.loads(rule.keywords_json)
        matches = [kw for kw in keywords if kw.lower() in text_lower]
        if matches:
            ranked.append((rule, matches))

    if not ranked:
        return ClassificationResult(
            category="UNCLASSIFIED",
            confidence=0.0,
            source="HEURISTIC",
            missing_information=[
                "Could not confidently match this description to a known grievance category — "
                "routed for manual categorisation."
            ],
        )

    ranked.sort(key=lambda pair: len(pair[1]), reverse=True)
    best_rule, best_matches = ranked[0]
    candidate_categories = [r.grievance_category for r, _ in ranked[:4]]

    keywords_total = max(len(json.loads(best_rule.keywords_json)), 1)
    confidence = round(min(0.95, 0.45 + 0.5 * (len(best_matches) / keywords_total)), 2)

    return ClassificationResult(
        category=best_rule.grievance_category,
        sub_category=best_rule.sub_category,
        entities=best_matches,
        candidate_categories=candidate_categories,
        confidence=confidence,
        source="HEURISTIC",
    )


def classify_complaint(db: Session, citizen_text: str) -> ClassificationResult:
    settings = get_settings()
    if not settings.ai_enabled:
        return _heuristic_classify(db, citizen_text)

    rules = _active_rules(db)
    allowed = [r.grievance_category for r in rules]
    catalogue = "\n".join(
        f"- {r.grievance_category}: {r.sub_category} (keywords: {', '.join(json.loads(r.keywords_json)[:6])})"
        for r in rules
    )

    system_prompt = (
        "You classify Indian public-grievance complaints for a routing system. "
        "You MUST choose `category` from the exact list of known categories provided below, or the "
        "literal string 'UNCLASSIFIED' if none plausibly fit. Never invent a new category name. "
        f"Known categories:\n{catalogue}\n"
        "Return strict JSON matching this shape: "
        '{"category": str, "sub_category": str|null, "entities": [str], '
        '"candidate_categories": [str], "confidence": float(0-1), "missing_information": [str]}'
    )

    try:
        result = structured_call(
            system_prompt=system_prompt,
            user_prompt=citizen_text,
            schema=ClassificationResult,
        )
    except LLMUnavailable:
        return _heuristic_classify(db, citizen_text)

    if result.category not in allowed and result.category != "UNCLASSIFIED":
        # The model didn't respect the allowed list — trust the rule-grounded fallback instead.
        return _heuristic_classify(db, citizen_text)

    result.source = "LLM"
    return result
