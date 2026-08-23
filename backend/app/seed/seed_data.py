"""Idempotent seed: government registry (organizations + responsibility
rules, loaded from the curated JSON files) + Faker-generated teams/officers
+ demo login identities + a batch of historical background grievances that
make the severity-clustering demo (repeated complaints -> higher severity)
work reliably on a fresh database. See docs/IGOD_DATA_INVESTIGATION.md for
the organisation-data provenance strategy."""

import json
import logging
import random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from faker import Faker
from sqlalchemy.orm import Session

from app.models.auth import User
from app.models.dispute import Dispute
from app.models.evidence import Evidence, EvidenceReview
from app.models.grievance import Grievance
from app.models.org import Officer, OfficerWorkload, Organization, ResponsibilityRule, Team
from app.services.audit import log_event
from app.services.sla import compute_sla
from app.utils.ids import new_id

logger = logging.getLogger(__name__)
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "government"
fake = Faker("en_IN")
Faker.seed(20260823)
random.seed(20260823)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _parse_date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def seed_organizations(db: Session) -> None:
    payload = json.loads((DATA_DIR / "organizations.json").read_text(encoding="utf-8"))
    for org in payload["organizations"]:
        db.add(
            Organization(
                id=org["id"],
                parent_organization_id=org.get("parent_organization_id"),
                name=org["name"],
                short_name=org.get("short_name"),
                organization_type=org["organization_type"],
                level=org["level"],
                jurisdiction_type=org.get("jurisdiction_type"),
                jurisdiction_value=org.get("jurisdiction_value"),
                official_website=org.get("official_website"),
                address=org.get("address"),
                source=org["source"],
                source_url=org.get("source_url"),
                retrieved_at=_parse_date(org.get("retrieved_at")),
                synthetic=org.get("synthetic", False),
            )
        )
    db.commit()


def seed_responsibility_rules(db: Session) -> None:
    payload = json.loads((DATA_DIR / "responsibility_rules.json").read_text(encoding="utf-8"))
    for rule in payload["rules"]:
        db.add(
            ResponsibilityRule(
                id=rule["id"],
                grievance_category=rule["grievance_category"],
                sub_category=rule.get("sub_category"),
                keywords_json=json.dumps(rule["keywords"]),
                primary_organization_id=rule["primary_organization_id"],
                secondary_organization_id=rule.get("secondary_organization_id"),
                primary_team_id=rule.get("primary_team_id"),
                jurisdiction_type=rule.get("jurisdiction_type", "ANY"),
                jurisdiction_value=rule.get("jurisdiction_value"),
                responsibility_type=rule.get("responsibility_type", "PRIMARY"),
                transfer_allowed=rule.get("transfer_allowed", True),
                transfer_conditions=rule.get("transfer_conditions"),
                required_evidence_json=json.dumps(rule.get("required_evidence", [])),
                default_sla_hours=rule.get("default_sla_hours", 120),
                source=rule.get("source", "PROTOTYPE_REGISTRY"),
                confidence=rule.get("confidence", 0.8),
            )
        )
    db.commit()


def seed_teams(db: Session) -> dict[str, Team]:
    teams_spec = [
        ("TEAM-RMC-ROADS", "ORG-RAJNAGAR-MC", None, "Roads & Infrastructure Division", "DIVISION"),
        ("TEAM-RMC-ROADS-A", "ORG-RAJNAGAR-MC", "TEAM-RMC-ROADS", "Road Maintenance Team A", "FIELD_TEAM"),
        ("TEAM-RMC-ROADS-B", "ORG-RAJNAGAR-MC", "TEAM-RMC-ROADS", "Road Maintenance Team B", "FIELD_TEAM"),
        ("TEAM-RMC-WATER", "ORG-RAJNAGAR-MC", None, "Water Supply Division", "DIVISION"),
        ("TEAM-RMC-SANITATION", "ORG-RAJNAGAR-MC", None, "Sanitation Division", "DIVISION"),
        ("TEAM-RMC-GRIEVANCE-CELL", "ORG-RAJNAGAR-MC", None, "Grievance Cell", "REVIEW_CELL"),
        ("TEAM-REDB-FIELD", "ORG-RAJNAGAR-ELEC", None, "Field Operations Team", "FIELD_TEAM"),
        ("TEAM-RCTP-ENFORCEMENT", "ORG-RAJNAGAR-TRAFFIC", None, "Enforcement Wing", "FIELD_TEAM"),
        ("TEAM-BTIL-COORD", "ORG-TELECOM-INFRA", None, "Network Coordination Team", "FIELD_TEAM"),
        ("TEAM-PWD-HIGHWAYS", "ORG-TN-PWD", None, "Highways Division", "DIVISION"),
        ("TEAM-EPFO-GRIEVANCE", "ORG-EPFO-RO-CHENNAI", None, "Regional Grievance Cell", "REVIEW_CELL"),
        ("TEAM-DOT-CONSUMER", "ORG-DOT-TERM-TN", None, "Consumer Grievance Cell", "REVIEW_CELL"),
        ("TEAM-NHAI-PIU", "ORG-NHAI", None, "Project Implementation Unit", "DIVISION"),
    ]
    teams: dict[str, Team] = {}
    for team_id, org_id, parent_id, name, team_type in teams_spec:
        team = Team(
            id=team_id, organization_id=org_id, parent_team_id=parent_id,
            name=name, team_type=team_type, jurisdiction="Rajanagar",
        )
        db.add(team)
        teams[team_id] = team
    db.commit()
    return teams


def _make_officer(
    db: Session, *, officer_id: str, org_id: str, team_id: str | None, name: str,
    designation: str, role_type: str, employee_code: str, reports_to: str | None,
    email: str | None = None, phone: str | None = None,
) -> Officer:
    officer = Officer(
        id=officer_id, organization_id=org_id, team_id=team_id, name=name,
        designation=designation, role_type=role_type, employee_code=employee_code,
        email=email or f"{employee_code.lower()}@demo.gov.in", phone=phone or fake.phone_number(),
        reports_to_officer_id=reports_to, jurisdiction="Rajanagar",
        source="synthetic_demo_data", synthetic=True,
    )
    db.add(officer)
    return officer


def seed_officers_and_users(db: Session) -> dict[str, str]:
    """Returns a map of demo persona -> user_id for the login screen."""
    # --- Fixed, demo-login-linked officers (deterministic, not Faker) ---
    sup = _make_officer(
        db, officer_id="OFF-DEMO-SUP", org_id="ORG-RAJNAGAR-MC", team_id="TEAM-RMC-ROADS",
        name="Lakshmi Iyer", designation="Superintending Engineer (Roads Division)",
        role_type="SUPERVISORY_OFFICER", employee_code="SYN-GOV-00002", reports_to=None,
        email="lakshmi.iyer@demo.gov.in",
    )
    go = _make_officer(
        db, officer_id="OFF-DEMO-GO", org_id="ORG-RAJNAGAR-MC", team_id="TEAM-RMC-ROADS-A",
        name="Arjun Mehta", designation="Executive Engineer (Roads)",
        role_type="GRIEVANCE_OFFICER", employee_code="SYN-GOV-00001", reports_to="OFF-DEMO-SUP",
        email="arjun.mehta@demo.gov.in",
    )
    verify = _make_officer(
        db, officer_id="OFF-DEMO-VERIFY", org_id="ORG-RAJNAGAR-MC", team_id="TEAM-RMC-GRIEVANCE-CELL",
        name="Kabir Sheikh", designation="Verification & Compliance Officer",
        role_type="VERIFICATION_OFFICER", employee_code="SYN-GOV-00003", reports_to="OFF-DEMO-SUP",
        email="kabir.sheikh@demo.gov.in",
    )
    _make_officer(
        db, officer_id="OFF-DEMO-REVIEWER2", org_id="ORG-RAJNAGAR-MC", team_id="TEAM-RMC-GRIEVANCE-CELL",
        name="Sunita Nair", designation="Grievance Cell Review Officer",
        role_type="REVIEW_OFFICER", employee_code="SYN-GOV-00004", reports_to="OFF-DEMO-SUP",
        email="sunita.nair@demo.gov.in",
    )
    _make_officer(
        db, officer_id="OFF-DEMO-TELECOM", org_id="ORG-TELECOM-INFRA", team_id="TEAM-BTIL-COORD",
        name="Rohan Kapoor", designation="Nodal Coordinator (Network Operations)",
        role_type="DESIGNATED_OFFICER", employee_code="SYN-GOV-00005", reports_to=None,
        email="rohan.kapoor@demo.gov.in",
    )

    # --- Faker-generated officers filling out the rest of the org chart ---
    faker_officers = [
        ("OFF-WATER-SUP", "ORG-RAJNAGAR-MC", "TEAM-RMC-WATER", "Deputy Commissioner (Water Supply)", "SUPERVISORY_OFFICER", "SYN-GOV-00006", None),
        ("OFF-WATER-GO", "ORG-RAJNAGAR-MC", "TEAM-RMC-WATER", "Assistant Executive Engineer (Water)", "GRIEVANCE_OFFICER", "SYN-GOV-00007", "OFF-WATER-SUP"),
        ("OFF-SANITATION-SUP", "ORG-RAJNAGAR-MC", "TEAM-RMC-SANITATION", "Sanitary Inspector-in-Charge", "SUPERVISORY_OFFICER", "SYN-GOV-00008", None),
        ("OFF-SANITATION-GO", "ORG-RAJNAGAR-MC", "TEAM-RMC-SANITATION", "Sanitary Inspector", "GRIEVANCE_OFFICER", "SYN-GOV-00009", "OFF-SANITATION-SUP"),
        ("OFF-ELEC-SUP", "ORG-RAJNAGAR-ELEC", "TEAM-REDB-FIELD", "Executive Engineer (Distribution)", "SUPERVISORY_OFFICER", "SYN-GOV-00010", None),
        ("OFF-ELEC-GO", "ORG-RAJNAGAR-ELEC", "TEAM-REDB-FIELD", "Assistant Engineer (O&M)", "GRIEVANCE_OFFICER", "SYN-GOV-00011", "OFF-ELEC-SUP"),
        ("OFF-TRAFFIC-SUP", "ORG-RAJNAGAR-TRAFFIC", "TEAM-RCTP-ENFORCEMENT", "Deputy Commissioner of Police (Traffic)", "SUPERVISORY_OFFICER", "SYN-GOV-00012", None),
        ("OFF-TRAFFIC-GO", "ORG-RAJNAGAR-TRAFFIC", "TEAM-RCTP-ENFORCEMENT", "Traffic Inspector", "GRIEVANCE_OFFICER", "SYN-GOV-00013", "OFF-TRAFFIC-SUP"),
        ("OFF-PWD-SUP", "ORG-TN-PWD", "TEAM-PWD-HIGHWAYS", "Superintending Engineer (Highways)", "SUPERVISORY_OFFICER", "SYN-GOV-00014", None),
        ("OFF-PWD-GO", "ORG-TN-PWD", "TEAM-PWD-HIGHWAYS", "Assistant Divisional Engineer", "GRIEVANCE_OFFICER", "SYN-GOV-00015", "OFF-PWD-SUP"),
        ("OFF-EPFO-SUP", "ORG-EPFO-RO-CHENNAI", "TEAM-EPFO-GRIEVANCE", "Regional PF Commissioner", "SUPERVISORY_OFFICER", "SYN-GOV-00016", None),
        ("OFF-EPFO-GO", "ORG-EPFO-RO-CHENNAI", "TEAM-EPFO-GRIEVANCE", "Assistant PF Commissioner (Grievance)", "GRIEVANCE_OFFICER", "SYN-GOV-00017", "OFF-EPFO-SUP"),
        ("OFF-DOT-SUP", "ORG-DOT-TERM-TN", "TEAM-DOT-CONSUMER", "Deputy Director General (TERM Cell)", "SUPERVISORY_OFFICER", "SYN-GOV-00018", None),
        ("OFF-DOT-GO", "ORG-DOT-TERM-TN", "TEAM-DOT-CONSUMER", "Deputy Director (Consumer Grievance)", "GRIEVANCE_OFFICER", "SYN-GOV-00019", "OFF-DOT-SUP"),
        ("OFF-NHAI-SUP", "ORG-NHAI", "TEAM-NHAI-PIU", "Project Director", "SUPERVISORY_OFFICER", "SYN-GOV-00020", None),
        ("OFF-NHAI-GO", "ORG-NHAI", "TEAM-NHAI-PIU", "Manager (Technical) — Grievance Cell", "GRIEVANCE_OFFICER", "SYN-GOV-00021", "OFF-NHAI-SUP"),
    ]
    for officer_id, org_id, team_id, designation, role_type, code, reports_to in faker_officers:
        _make_officer(
            db, officer_id=officer_id, org_id=org_id, team_id=team_id, name=fake.name(),
            designation=designation, role_type=role_type, employee_code=code, reports_to=reports_to,
        )
    db.commit()

    all_officer_ids = [go.id, sup.id, verify.id, "OFF-DEMO-REVIEWER2", "OFF-DEMO-TELECOM"] + [o[0] for o in faker_officers]
    for officer_id in all_officer_ids:
        db.add(
            OfficerWorkload(
                officer_id=officer_id,
                open_cases=random.randint(4, 12) if officer_id == "OFF-DEMO-GO" else random.randint(6, 34),
                critical_cases=random.randint(0, 4),
                overdue_cases=random.randint(0, 3),
                average_resolution_hours=round(random.uniform(20, 90), 1),
                current_capacity=random.randint(25, 40),
                availability_status="AVAILABLE",
            )
        )
    db.commit()

    citizen = User(id="USER-DEMO-CITIZEN", role="CITIZEN", name="Demo Citizen", mobile="+919800000001", is_demo=True)
    officer_user = User(id="USER-DEMO-OFFICER", role="GRIEVANCE_OFFICER", name=go.name, mobile="+919800000002", is_demo=True)
    supervisor_user = User(id="USER-DEMO-SUPERVISOR", role="SUPERVISOR", name=sup.name, mobile="+919800000003", is_demo=True)
    verify_user = User(id="USER-DEMO-VERIFIER", role="VERIFICATION_AGENT", name=verify.name, mobile="+919800000004", is_demo=True)
    db.add_all([citizen, officer_user, supervisor_user, verify_user])
    go.user_id = officer_user.id
    sup.user_id = supervisor_user.id
    verify.user_id = verify_user.id
    db.commit()

    return {
        "CITIZEN": citizen.id,
        "GRIEVANCE_OFFICER": officer_user.id,
        "SUPERVISOR": supervisor_user.id,
        "VERIFICATION_AGENT": verify_user.id,
    }


ROAD_LOCALITY = "Lakeview Road, Ward 7, Rajanagar"
WATER_LOCALITY = "Ganga Nagar, Ward 3, Rajanagar"


def _background_grievance(
    db: Session, *, category: str, locality: str, district: str, text: str, days_ago: int,
    status: str, primary_org: str, supporting_orgs: list[str], sla_violated: bool = False,
    transfer_attempts: int = 0, assigned_officer: str | None = None, supervisor: str | None = None,
) -> Grievance:
    created = _utcnow() - timedelta(days=days_ago, hours=random.randint(0, 20))
    priority, hours, _ = compute_sla(severity_score=45, rule_default_sla_hours=72)
    grievance = Grievance(
        id=new_id("GRV"),
        code=f"CPG-2026-{random.randint(10000, 99999)}",
        citizen_user_id=f"SIM-CITIZEN-{random.randint(1000, 9999)}",
        citizen_text=text,
        state="Tamil Nadu", district=district, locality=locality,
        category=category, entities_json="[]", classification_confidence=0.8, classification_source="HEURISTIC",
        primary_organization_id=primary_org, supporting_organization_ids_json=json.dumps(supporting_orgs),
        responsibility_reason="Historical background record (seed data).", responsibility_confident=True,
        severity_score=45, severity_breakdown_json="[]", priority=priority,
        sla_hours=hours, deadline_at=created + timedelta(hours=hours), sla_violated=sla_violated,
        assigned_officer_id=assigned_officer, supervisor_officer_id=supervisor,
        status=status, transfer_attempt_count=transfer_attempts,
        created_at=created, updated_at=created,
    )
    db.add(grievance)
    return grievance


def seed_background_grievances(db: Session) -> None:
    road_texts = [
        "Road near my house has been dug up for cable work for over two weeks, still not fixed.",
        "Telecom company cut the road for fiber laying and never restored it, very dangerous for two-wheelers.",
        "The excavation for cable laying near the school gate has left a trench that floods when it rains.",
        "Municipality says telecom company is responsible, telecom company says municipality should fix it.",
        "Road cut open for OFC cable work three weeks back, no repair yet, dust everywhere.",
        "Same stretch of road dug up again for cable work, third time this year.",
        "Children walking to school have to cross an open trench left after cable laying.",
        "Complained last month about the same road cut for telecom cable, nothing has changed.",
        "Two-wheeler accident happened because of the open trench from the cable work.",
        "The contractor doing cable work left loose soil and debris blocking half the road.",
        "Road restoration promised after telecom cable work but only temporary patching was done.",
    ]
    for i, text in enumerate(road_texts):
        _background_grievance(
            db, category="ROAD_DAMAGE_TELECOM_EXCAVATION", locality=ROAD_LOCALITY, district="Rajanagar District",
            text=text, days_ago=random.randint(2, 18),
            status=random.choice(["ACTION_PENDING", "ACTION_IN_PROGRESS", "ACTION_PENDING", "RESOLVED"]),
            primary_org="ORG-RAJNAGAR-MC", supporting_orgs=["ORG-TELECOM-INFRA"],
            sla_violated=(i == 3), transfer_attempts=(1 if i == 5 else 0),
            assigned_officer="OFF-DEMO-GO" if i % 3 == 0 else None,
        )

    water_texts = [
        "No water supply for the third day in a row in our street.",
        "Water comes only for 20 minutes every alternate day, not enough for the whole street.",
        "Pipeline leak near the junction is wasting water and flooding the lane.",
        "Water supply has been irregular for two weeks now, tanker never arrives on time.",
        "Muddy water is coming through the tap, unsafe to drink.",
        "Entire block has had no water supply since Monday.",
    ]
    for i, text in enumerate(water_texts):
        _background_grievance(
            db, category="WATER_SUPPLY_DISRUPTION", locality=WATER_LOCALITY, district="Rajanagar District",
            text=text, days_ago=random.randint(1, 10),
            status=random.choice(["ACTION_PENDING", "ACTION_IN_PROGRESS", "ACTION_PENDING"]),
            primary_org="ORG-RAJNAGAR-MC", supporting_orgs=[],
            sla_violated=(i == 2),
        )
    db.commit()


def seed_showcase_complaints(db: Session, *, citizen_user_id: str) -> None:
    from app.services.severity import compute_severity

    # --- Complaint B: repeated water complaint, fully "live" (severity computed for real) ---
    score, factors, _ = compute_severity(
        db, category="WATER_SUPPLY_DISRUPTION", locality=WATER_LOCALITY, district="Rajanagar District",
        citizen_user_id=citizen_user_id,
    )
    priority, hours, deadline = compute_sla(severity_score=score, rule_default_sla_hours=48)
    created = _utcnow() - timedelta(days=2)
    water = Grievance(
        id=new_id("GRV"), code=f"CPG-2026-{random.randint(10000, 99999)}",
        citizen_user_id=citizen_user_id,
        citizen_text="There has been no water supply on our street for the last two days. Several neighbours are also affected.",
        state="Tamil Nadu", district="Rajanagar District", locality=WATER_LOCALITY,
        category="WATER_SUPPLY_DISRUPTION", entities_json=json.dumps(["water supply", "no water"]),
        classification_confidence=0.88, classification_source="HEURISTIC",
        primary_organization_id="ORG-RAJNAGAR-MC", supporting_organization_ids_json="[]",
        responsibility_reason="Water supply disruption is a core municipal responsibility for Rajanagar Municipal Corporation.",
        responsibility_confident=True,
        severity_score=score, severity_breakdown_json=json.dumps([f.__dict__ for f in factors]), priority=priority,
        sla_hours=hours, deadline_at=deadline, assigned_officer_id="OFF-WATER-GO", supervisor_officer_id="OFF-WATER-SUP",
        status="ACTION_IN_PROGRESS", created_at=created, updated_at=created,
    )
    db.add(water)
    db.commit()
    for action, desc, icon in [
        ("SUBMITTED", "Complaint registered by citizen.", "submit"),
        ("CLASSIFIED", "AI classified as Water Supply Disruption.", "ai"),
        ("RESPONSIBILITY_IDENTIFIED", "Rajanagar Municipal Corporation identified as primary owner.", "org"),
        ("ASSIGNED", f"Assigned to {fake.name() if False else 'Water Supply Division'} grievance officer.", "assign"),
    ]:
        log_event(db, grievance_id=water.id, actor_type="SYSTEM" if action != "CLASSIFIED" else "AI",
                   action=action, description=desc, icon=icon)

    # --- Complaint D: sensitive mode example ---
    created_d = _utcnow() - timedelta(days=4)
    sensitive = Grievance(
        id=new_id("GRV"), code=f"CPG-2026-{random.randint(10000, 99999)}",
        citizen_user_id=citizen_user_id,
        citizen_text="A local contractor has encroached on the public footpath near the market and is threatening residents who complain.",
        state="Tamil Nadu", district="Rajanagar District", locality="Market Road, Ward 9, Rajanagar",
        category="ENCROACHMENT_PUBLIC_LAND", entities_json=json.dumps(["encroachment", "footpath"]),
        classification_confidence=0.7, classification_source="HEURISTIC", sensitive_mode=True,
        primary_organization_id="ORG-RAJNAGAR-MC", supporting_organization_ids_json="[]",
        responsibility_reason="Encroachment on public land falls under the Municipal Corporation's jurisdiction.",
        responsibility_confident=True,
        severity_score=30, severity_breakdown_json="[]", priority="NORMAL",
        sla_hours=120, deadline_at=created_d + timedelta(hours=120),
        status="ACTION_PENDING", created_at=created_d, updated_at=created_d,
    )
    db.add(sensitive)
    db.commit()
    log_event(db, grievance_id=sensitive.id, actor_type="SYSTEM", action="SUBMITTED",
              description="Complaint registered with Sensitive Mode enabled. Citizen identity is protected from the responding agency.",
              icon="shield")

    # --- Complaint E: disputed closure example ---
    created_e = _utcnow() - timedelta(days=9)
    disputed = Grievance(
        id=new_id("GRV"), code=f"CPG-2026-{random.randint(10000, 99999)}",
        citizen_user_id=citizen_user_id,
        citizen_text="Garbage has not been collected from our street corner for over a week, it is starting to smell.",
        state="Tamil Nadu", district="Rajanagar District", locality="4th Cross Street, Ward 5, Rajanagar",
        category="GARBAGE_COLLECTION", entities_json=json.dumps(["garbage"]),
        classification_confidence=0.9, classification_source="HEURISTIC",
        primary_organization_id="ORG-RAJNAGAR-MC", supporting_organization_ids_json="[]",
        responsibility_reason="Garbage collection is a core Sanitation Division responsibility.",
        responsibility_confident=True,
        severity_score=25, severity_breakdown_json="[]", priority="NORMAL",
        sla_hours=48, deadline_at=created_e + timedelta(hours=48),
        assigned_officer_id="OFF-SANITATION-GO", supervisor_officer_id="OFF-SANITATION-SUP",
        status="DISPUTED", resolution_summary="Officer marked resolved: garbage cleared as per routine schedule.",
        created_at=created_e, updated_at=created_e + timedelta(days=2),
    )
    db.add(disputed)
    db.commit()
    dispute = Dispute(
        id=new_id("DSP"), grievance_id=disputed.id, citizen_user_id=citizen_user_id,
        reason="The garbage pile is still there. Nothing was actually collected before this was marked resolved.",
        status="OPEN", created_at=created_e + timedelta(days=2, hours=3),
    )
    db.add(dispute)
    db.commit()
    for action, actor, desc, icon in [
        ("SUBMITTED", "SYSTEM", "Complaint registered by citizen.", "submit"),
        ("ASSIGNED", "SYSTEM", "Assigned to Sanitation Division grievance officer.", "assign"),
        ("RESOLVED", "OFFICER", "Officer marked the complaint resolved.", "check"),
        ("DISPUTED", "CITIZEN", "Citizen disputed the resolution: garbage was not actually collected.", "flag"),
    ]:
        log_event(db, grievance_id=disputed.id, actor_type=actor, action=action, description=desc, icon=icon)


def seed_all(db: Session, *, force: bool = False) -> dict:
    if not force and db.query(Organization).count() > 0:
        return {"status": "already_seeded"}

    logger.info("Seeding government registry and demo data...")
    seed_organizations(db)
    seed_responsibility_rules(db)
    seed_teams(db)
    persona_users = seed_officers_and_users(db)
    seed_background_grievances(db)
    seed_showcase_complaints(db, citizen_user_id=persona_users["CITIZEN"])

    return {
        "status": "seeded",
        "organizations": db.query(Organization).count(),
        "responsibility_rules": db.query(ResponsibilityRule).count(),
        "officers": db.query(Officer).count(),
        "background_grievances": db.query(Grievance).count(),
        "demo_users": persona_users,
    }
