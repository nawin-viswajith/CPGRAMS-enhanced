"""Grievance validity gate — is this actually a public-service grievance?

Mirrors CPGRAMS' real intake protocol rather than inventing our own bar:
a Grievance Redress Officer may mark a submission SPAM/FRIVOLOUS (auto-closed,
no Action Taken Report required, no officer workload created), and categories
such as RTI requests, sub-judice matters, religious/communal disputes,
government employees' own service matters, generic suggestions, and anything
touching sovereignty/foreign relations fall outside the scheme's scope and are
closed with the rule position stated to the citizen instead of being routed
for action. CPGRAMS 7.0 similarly runs AI-powered spam/bulk-grievance
detection ahead of normal processing.

Per PROMPT.md #36 (AI failure -> deterministic fallback, never invent) and
the citizen-first principle, this gate is deliberately conservative: a false
rejection of a real complaint is worse than a missed spam one. The heuristic
only trips on unambiguous gibberish/placeholder/repetition; anything it isn't
sure about — and anything the LLM is unsure about — is left VALID for a human
grievance officer to judge, never silently blocked.
"""

import re

from app.ai.llm_client import LLMUnavailable, structured_call
from app.config import get_settings
from app.schemas.ai import GrievanceValidityResult

_JUNK_WORDS = {
    "test", "testing", "asdf", "asdfasdf", "qwerty", "xx", "xxx", "xxxx", "abc", "abcd",
    "hello", "hi", "sample", "demo", "dummy", "lorem", "ipsum", "na", "none", "nil", "blah",
}


def _heuristic_check(text: str) -> GrievanceValidityResult | None:
    normalized = text.strip().lower()

    # Only flags text that is ENTIRELY a short unit (1-6 chars) repeated end
    # to end, e.g. "aaaaaaaaaaaaaaa" or "asdfasdfasdfasdf" — natural language
    # essentially never has this shape, so this can't false-positive on a
    # real (even oddly worded) complaint the way a letter-diversity ratio
    # would (ordinary English prose already has low unique-letter/length
    # ratios simply from being longer, which is not a signal of gibberish).
    compact = re.sub(r"[^a-z0-9]", "", normalized)
    if len(compact) >= 15 and re.fullmatch(r"(.{1,6})\1{2,}", compact):
        return GrievanceValidityResult(
            valid=False,
            category="SPAM_OR_FRIVOLOUS",
            reason="This text looks like repeated or random characters rather than a description of a problem.",
            confidence=0.9,
            source="HEURISTIC",
        )

    words = re.findall(r"[a-z0-9']+", normalized)
    if len(words) >= 4 and set(words).issubset(_JUNK_WORDS):
        return GrievanceValidityResult(
            valid=False,
            category="SPAM_OR_FRIVOLOUS",
            reason="This text only contains placeholder/test words and does not describe an actual problem.",
            confidence=0.9,
            source="HEURISTIC",
        )
    if len(words) >= 3 and len(set(words)) == 1:
        return GrievanceValidityResult(
            valid=False,
            category="SPAM_OR_FRIVOLOUS",
            reason="The same word is simply repeated and does not describe an actual problem.",
            confidence=0.85,
            source="HEURISTIC",
        )

    return None


_SYSTEM_PROMPT = (
    "You are the intake gate for India's CPGRAMS public grievance portal. Decide whether the citizen's "
    "text is a genuine, actionable public-service grievance. Mark valid=false ONLY when it clearly falls "
    "into one of these out-of-scope categories, and set `category` accordingly:\n"
    "- SPAM_OR_FRIVOLOUS: gibberish, keyboard-mashing, placeholder/test text, or an abusive/joke message "
    "with no real complaint content.\n"
    "- OUT_OF_SCOPE_RTI: this is a Right to Information request, not a grievance.\n"
    "- OUT_OF_SCOPE_SUBJUDICE: the matter is already pending or decided in a court of law.\n"
    "- OUT_OF_SCOPE_RELIGIOUS: a religious/communal dispute, not a public-service delivery issue.\n"
    "- OUT_OF_SCOPE_SERVICE_MATTER: a government employee's own internal service/HR grievance.\n"
    "- OUT_OF_SCOPE_SUGGESTION: a generic suggestion or feedback with no specific problem to redress.\n"
    "- OUT_OF_SCOPE_SOVEREIGNTY: touches on territorial integrity or relations with foreign countries.\n"
    "If it describes any real, specific civic/public-service problem — even briefly or informally worded — "
    "mark valid=true, category='VALID'. When genuinely unsure, prefer valid=true so a human grievance "
    "officer reviews it rather than the system silently rejecting a real complaint. Return strict JSON: "
    '{"valid": bool, "category": str, "reason": str, "confidence": float(0-1)}'
)


def assess_grievance_validity(text: str) -> GrievanceValidityResult:
    heuristic_hit = _heuristic_check(text)
    if heuristic_hit is not None:
        return heuristic_hit

    settings = get_settings()
    if not settings.ai_enabled:
        return GrievanceValidityResult(valid=True, category="VALID", source="HEURISTIC")

    try:
        result = structured_call(system_prompt=_SYSTEM_PROMPT, user_prompt=text, schema=GrievanceValidityResult)
        result.source = "LLM"
        return result
    except LLMUnavailable:
        return GrievanceValidityResult(valid=True, category="VALID", source="HEURISTIC")
