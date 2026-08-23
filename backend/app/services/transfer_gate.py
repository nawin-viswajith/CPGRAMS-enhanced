"""Deterministic transfer gate. AI may add a natural-language explanation,
but APPROVE/BLOCK is always decided here from the responsibility registry
and the submitted checklist — see PROMPT.md #21."""

from dataclasses import dataclass

from app.models.org import ResponsibilityRule
from app.schemas.transfer import TransferChecklist

REPEATED_TRANSFER_WARNING_THRESHOLD = 2
REPEATED_TRANSFER_ESCALATION_THRESHOLD = 3


@dataclass
class TransferGateResult:
    approved: bool
    reason: str
    missing_requirements: list[str]


def evaluate_transfer(
    *,
    rule: ResponsibilityRule | None,
    current_organization_id: str,
    to_organization_id: str,
    checklist: TransferChecklist,
    reason_text: str,
) -> TransferGateResult:
    missing: list[str] = []

    if rule is None:
        return TransferGateResult(
            False,
            "No responsibility rule is on file for this grievance category, so responsibility cannot be "
            "confirmed. Transfer requires supervisor/manual verification before it can proceed.",
            ["Responsibility registry match"],
        )

    if not rule.transfer_allowed:
        return TransferGateResult(
            False,
            rule.transfer_conditions or "This is treated as a core, non-transferable function for the "
            "responsible organisation.",
            ["Supervisor override"],
        )

    recognised_targets = {rule.primary_organization_id, rule.secondary_organization_id}
    if to_organization_id not in recognised_targets or to_organization_id == current_organization_id:
        return TransferGateResult(
            False,
            "The target organisation is not recognised as primary or supporting for this grievance "
            "category in the responsibility registry.",
            ["Target organisation recognised by responsibility registry"],
        )

    if not checklist.jurisdiction_matches:
        missing.append("Jurisdiction confirmation")
    if not checklist.reason_provided or not reason_text.strip():
        missing.append("Transfer reason")
    if not checklist.current_org_confirmed_non_responsible:
        missing.append("Confirmation that the current organisation is not responsible")
    if not checklist.target_org_confirmed_responsible:
        missing.append("Confirmation that the target organisation is responsible")

    # The registry's own transfer_conditions (e.g. "requires a documented
    # excavation permit and proof the damage is attributable to it") is the
    # substantive bar — a checked box alone is not enough evidence.
    if rule.transfer_conditions and not checklist.supporting_evidence_provided:
        missing.append("Supporting evidence required by the responsibility registry")

    if missing:
        return TransferGateResult(
            False,
            rule.transfer_conditions
            or "Required checklist items are missing before this transfer can be approved.",
            missing,
        )

    return TransferGateResult(True, "All checklist and responsibility-registry requirements were met.", [])


def escalation_level(attempt_number: int) -> str | None:
    if attempt_number >= REPEATED_TRANSFER_ESCALATION_THRESHOLD:
        return "VERIFICATION_AGENT"
    if attempt_number >= REPEATED_TRANSFER_WARNING_THRESHOLD:
        return "WARNING"
    return None
