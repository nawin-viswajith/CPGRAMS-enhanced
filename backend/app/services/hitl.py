"""Human-in-the-loop simulation. PROMPT.md #19: at least 2 synthetic
reviewers, decision recorded with reviewer identity + reason. The decision
rule is deterministic (not randomised) so a live demo is reproducible:
reviewers lean on whether a passing AI evidence review actually exists."""

import json
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.models.hitl import HitlCase, HitlReview
from app.models.org import Officer
from app.utils.ids import new_id

REVIEWER_IDS = ["OFF-DEMO-VERIFY", "OFF-DEMO-REVIEWER2"]


@dataclass
class HitlOutcome:
    hitl_case: HitlCase
    reviews: list[HitlReview]


def run_hitl_review(
    db: Session, *, grievance_id: str, trigger: str, latest_evidence_valid: bool | None,
    latest_evidence_relevance_score: int | None, context: dict,
) -> HitlOutcome:
    case = HitlCase(
        id=new_id("HITL"), grievance_id=grievance_id, trigger=trigger,
        context_json=json.dumps(context),
    )
    db.add(case)
    db.commit()

    if latest_evidence_relevance_score is None:
        thresholds = [0, 0]  # no evidence at all to evaluate -> both reviewers reject the claimed resolution
    else:
        thresholds = [70, 55]

    reviews: list[HitlReview] = []
    decisions: list[str] = []
    for reviewer_id, threshold in zip(REVIEWER_IDS, thresholds):
        officer = db.get(Officer, reviewer_id)
        score = latest_evidence_relevance_score or 0
        approve = latest_evidence_relevance_score is not None and score >= threshold
        decision = "APPROVE" if approve else "REJECT"
        decisions.append(decision)
        reason = (
            f"Evidence relevance score {score}/100 meets the review threshold ({threshold})."
            if approve
            else (
                "No verifiable evidence was on file for this resolution."
                if latest_evidence_relevance_score is None
                else f"Evidence relevance score {score}/100 is below the review threshold ({threshold})."
            )
        )
        review = HitlReview(
            id=new_id("HREV"), hitl_case_id=case.id, reviewer_officer_id=reviewer_id,
            reviewer_name=officer.name if officer else reviewer_id, decision=decision, reason=reason,
        )
        db.add(review)
        reviews.append(review)

    if decisions[0] == decisions[1] == "APPROVE":
        final = "APPROVED"
    elif decisions[0] == decisions[1] == "REJECT":
        final = "REJECTED"
    else:
        final = "ESCALATE"

    case.final_decision = final
    db.add(case)
    db.commit()
    db.refresh(case)
    return HitlOutcome(hitl_case=case, reviews=reviews)
