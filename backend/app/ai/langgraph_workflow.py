"""The main grievance intake pipeline, expressed as a small LangGraph graph
(PROMPT.md #10): classify -> resolve responsibility -> severity -> SLA ->
assign. Each node is a plain, auditable function; nothing here lets the LLM
touch state transitions directly. If LangGraph itself is unavailable for
any reason, `run_intake_workflow` falls back to calling the same node
functions in sequence — the pipeline never becomes a hard dependency on one
library being importable."""

import logging
from typing import Any, TypedDict

from sqlalchemy.orm import Session

from app.ai.classify import classify_complaint
from app.rules.responsibility_resolver import resolve_responsibility
from app.services.assignment import assign_grievance_officer_and_supervisor
from app.services.severity import compute_severity
from app.services.sla import compute_sla

logger = logging.getLogger(__name__)


class GrievanceState(TypedDict, total=False):
    db: Any
    grievance_id: str
    citizen_text: str
    citizen_user_id: str
    locality: str | None
    district: str | None

    category: str | None
    sub_category: str | None
    entities: list
    classification_confidence: float
    classification_source: str
    classification_missing_information: list

    rule_id: str | None
    primary_organization_id: str | None
    primary_team_id: str | None
    secondary_organization_id: str | None
    responsibility_type: str | None
    responsibility_reason: str
    responsibility_confident: bool
    required_evidence: list
    rule_default_sla_hours: int

    severity_score: int
    severity_breakdown: list
    similar_count: int

    priority: str
    sla_hours: int
    deadline_at: str

    assigned_officer_id: str | None
    supervisor_officer_id: str | None


def node_classify(state: GrievanceState) -> dict:
    result = classify_complaint(state["db"], state["citizen_text"])
    return {
        "category": result.category,
        "sub_category": result.sub_category,
        "entities": result.entities,
        "classification_confidence": result.confidence,
        "classification_source": result.source,
        "classification_missing_information": result.missing_information,
    }


def node_responsibility(state: GrievanceState) -> dict:
    result = resolve_responsibility(state["db"], category=state.get("category"))
    return {
        "rule_id": result.rule_id,
        "primary_organization_id": result.primary_organization_id,
        "primary_team_id": result.primary_team_id,
        "secondary_organization_id": result.secondary_organization_id,
        "responsibility_type": result.responsibility_type,
        "responsibility_reason": result.reason,
        "responsibility_confident": result.confident,
        "required_evidence": result.required_evidence,
        "rule_default_sla_hours": result.default_sla_hours,
    }


def node_severity(state: GrievanceState) -> dict:
    score, factors, similar = compute_severity(
        state["db"],
        category=state.get("category"),
        locality=state.get("locality"),
        district=state.get("district"),
        citizen_user_id=state["citizen_user_id"],
        exclude_id=state.get("grievance_id"),
    )
    return {
        "severity_score": score,
        "severity_breakdown": [f.__dict__ for f in factors],
        "similar_count": len(similar),
    }


def node_sla(state: GrievanceState) -> dict:
    priority, hours, deadline = compute_sla(
        severity_score=state.get("severity_score", 0),
        rule_default_sla_hours=state.get("rule_default_sla_hours", 120),
    )
    return {"priority": priority, "sla_hours": hours, "deadline_at": deadline.isoformat()}


def node_assign(state: GrievanceState) -> dict:
    org_id = state.get("primary_organization_id")
    if not org_id:
        return {"assigned_officer_id": None, "supervisor_officer_id": None}
    critical = state.get("priority") in ("CRITICAL", "HIGH")
    officer, supervisor = assign_grievance_officer_and_supervisor(
        state["db"], organization_id=org_id, team_id=state.get("primary_team_id"), critical=critical
    )
    return {
        "assigned_officer_id": officer.id if officer else None,
        "supervisor_officer_id": supervisor.id if supervisor else None,
    }


NODES = [node_classify, node_responsibility, node_severity, node_sla, node_assign]


def _run_sequential(state: GrievanceState) -> GrievanceState:
    for node in NODES:
        state.update(node(state))
    return state


def _build_compiled_graph():
    from langgraph.graph import END, StateGraph

    graph = StateGraph(GrievanceState)
    for node in NODES:
        graph.add_node(node.__name__, node)
    graph.set_entry_point(NODES[0].__name__)
    for a, b in zip(NODES, NODES[1:]):
        graph.add_edge(a.__name__, b.__name__)
    graph.add_edge(NODES[-1].__name__, END)
    return graph.compile()


def run_intake_workflow(
    db: Session, *, grievance_id: str, citizen_text: str, citizen_user_id: str,
    locality: str | None, district: str | None,
) -> GrievanceState:
    initial_state: GrievanceState = {
        "db": db,
        "grievance_id": grievance_id,
        "citizen_text": citizen_text,
        "citizen_user_id": citizen_user_id,
        "locality": locality,
        "district": district,
    }
    try:
        compiled = _build_compiled_graph()
        final_state = compiled.invoke(initial_state)
    except Exception:  # noqa: BLE001 - LangGraph unavailable/misconfigured must not break intake
        logger.exception("LangGraph execution failed; falling back to sequential node execution")
        final_state = _run_sequential(dict(initial_state))
    return final_state
