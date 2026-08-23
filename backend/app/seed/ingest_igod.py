"""Reusable IGOD ingestion script — Option B ("Programmatic ingestion") from
CPGRAMS_AI_Government_Organisation_Data_Model.md §13, and the promised
follow-up to docs/IGOD_DATA_INVESTIGATION.md.

Live-crawls the Integrated Government Online Directory (https://igod.gov.in)
for the full Union Ministries (category E002) and Union Departments (E003)
listings, follows each ministry's own "Departments (N)" sub-list to build a
real parent-child graph, and writes a snapshot JSON with full provenance
(source_url per record + retrieved_at) that `seed_data.py` merges with the
hand-modeled civic-body layer (which IGOD does not cover — see the docs).

Design choices, and why:
- Raw HTML responses are cached to disk under `raw_cache/` and re-used on
  rerun (`--force` to refetch) — this is both a resume/checkpoint mechanism
  and what keeps repeat runs from re-hitting IGOD's servers unnecessarily.
- A fixed, identifying User-Agent and a polite delay between every request —
  this is a small government directory, not a target to hammer.
- Every parse failure is logged and skipped rather than raising — a
  malformed or unexpected page must not abort the whole crawl.
- Two already-known bugs are fixed here (both found by testing this exact
  crawl against real IGOD responses): (1) IGOD's listing pages paginate via
  `?page=N`, not a single response — a naive single fetch silently returns
  only the first page; (2) the last entry in a listing has no following
  sibling to bound it, so a naive regex can bleed into an unrelated same-page
  sidebar widget (e.g. "New Additions") that reuses the same CSS class —
  each row is explicitly bounded against known next-section markers.

Usage:
  python -m app.seed.ingest_igod                     # crawl -> igod_snapshot.json only
  python -m app.seed.ingest_igod --write-organizations  # crawl, then merge into organizations.json

The merge step (`merge_into_organizations`) only touches the IGOD-sourced
records — it always preserves every existing PROTOTYPE_KNOWLEDGE/MODELED
entry (the civic-body layer IGOD doesn't cover) untouched, matching by id.
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import logging
import re
import time
import urllib.request
from datetime import date
from pathlib import Path

logger = logging.getLogger("ingest_igod")

BASE_URL = "https://igod.gov.in"
USER_AGENT = (
    "GrievanceLens-research-bot/1.0 (+hackathon PoC; respectful single-run crawl; "
    "see docs/IGOD_DATA_INVESTIGATION.md; non-commercial student project)"
)
REQUEST_DELAY_SECONDS = 1.0
RETRY_ATTEMPTS = 3
RETRY_BACKOFF_SECONDS = 2.0

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "government"
CACHE_DIR = DATA_DIR / "raw_cache"

# A last listing row has no following sibling to bound it against — cut at
# the nearest known next-section marker so a same-page sidebar widget that
# reuses `class="search-title"` (e.g. "New Additions") can't bleed in. The
# character cap is a generous backstop only — legitimate rows with an
# external-site title link run a few hundred chars longer than plain-title
# rows, so this must NOT be tight enough to truncate before the "Details"
# link (that silently drops detail_url for every externally-linked entry —
# a real bug hit and fixed while building this script).
MAX_ROW_LEN = 4000
NEXT_SECTION_MARKERS = ['class="post-widget"', "<h3>", 'id="relatedWebsite']


def _fetch(url: str, cache_key: str, *, force: bool = False) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / f"{cache_key}.html"
    if cache_path.exists() and not force:
        return cache_path.read_text(encoding="utf-8", errors="ignore")

    last_exc: Exception | None = None
    for attempt in range(1, RETRY_ATTEMPTS + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=20) as resp:
                html = resp.read().decode("utf-8", errors="ignore")
            cache_path.write_text(html, encoding="utf-8")
            time.sleep(REQUEST_DELAY_SECONDS)
            return html
        except Exception as exc:  # noqa: BLE001 - log and retry; never crash the whole crawl
            last_exc = exc
            logger.warning("fetch failed (attempt %d/%d) for %s: %s", attempt, RETRY_ATTEMPTS, url, exc)
            time.sleep(RETRY_BACKOFF_SECONDS * attempt)
    logger.error("giving up on %s after %d attempts: %s", url, RETRY_ATTEMPTS, last_exc)
    return ""


def _bound_row(raw_row: str) -> str:
    end = len(raw_row)
    for marker in NEXT_SECTION_MARKERS:
        pos = raw_row.find(marker)
        if pos != -1:
            end = min(end, pos)
    return raw_row[: min(end, MAX_ROW_LEN)]


def _parse_listing(html: str) -> tuple[int | None, list[dict]]:
    total_match = re.search(r'search-meta">\s*(\d+)\s*Results', html)
    total = int(total_match.group(1)) if total_match else None

    raw_rows = html.split('<div class="search-row">')[1:]
    entries = []
    for raw_row in raw_rows:
        row = _bound_row(raw_row)
        ext_match = re.search(
            r'<a href="([^"]+)" class="search-title"[^>]*>\s*([^<]+?)\s*(?:<span|</a>)', row, re.S
        )
        plain_match = re.search(r'<div class="search-title">\s*([^<]+?)\s*</div>', row, re.S)
        detail_match = re.search(r'href="(https://igod\.gov\.in/organization/[A-Za-z0-9_-]+)" class="btn-detail"', row)

        if ext_match:
            name, website = re.sub(r"\s+", " ", ext_match.group(2)).strip(), ext_match.group(1).strip()
        elif plain_match:
            name, website = re.sub(r"\s+", " ", plain_match.group(1)).strip(), None
        else:
            continue
        name = html_lib.unescape(name)

        entries.append({
            "name": name, "official_website": website,
            "detail_url": detail_match.group(1) if detail_match else None,
        })
    return total, entries


def _extract_address(html: str) -> str | None:
    m = re.search(r"<strong>Address:</strong>(.*?)(?:<strong>|</p>)", html, re.S)
    if not m:
        return None
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1))).strip(" ,")
    return html_lib.unescape(text) if text else None


def _sub_department_link(html: str) -> tuple[str | None, int]:
    m = re.search(
        r'href="(https://igod\.gov\.in/organization/[A-Za-z0-9_-]+/E003/list)">Departments \((\d+)\)</a>', html
    )
    return (m.group(1), int(m.group(2))) if m else (None, 0)


def fetch_full_listing(category_code: str, label: str, *, force: bool = False) -> list[dict]:
    """Fetches every page of a category listing (IGOD paginates via ?page=N)."""
    collected: dict[str, dict] = {}
    page = 1
    while True:
        url = f"{BASE_URL}/ug/{category_code}/organizations" + (f"?page={page}" if page > 1 else "")
        html = _fetch(url, f"{label}_p{page}", force=force)
        if not html:
            break
        total, entries = _parse_listing(html)
        if not entries:
            break
        new = 0
        for e in entries:
            key = e["detail_url"] or e["name"]
            if key not in collected:
                collected[key] = e
                new += 1
        logger.info("%s page %d: +%d new (running total %d/%s)", label, page, new, len(collected), total)
        if new == 0 or (total and len(collected) >= total):
            break
        page += 1
    return list(collected.values())


def fetch_hierarchy(ministries: list[dict], *, force: bool = False) -> list[dict]:
    """For each ministry, fetch its detail page (address) and department sub-list (real parent links)."""
    hierarchy = []
    for i, ministry in enumerate(ministries):
        logger.info("[%d/%d] %s", i + 1, len(ministries), ministry["name"])
        if not ministry["detail_url"]:
            hierarchy.append({**ministry, "address": None, "departments": []})
            continue

        safe_name = re.sub(r"[^A-Za-z0-9]", "_", ministry["name"])[:40]
        detail_html = _fetch(ministry["detail_url"], f"detail_{safe_name}", force=force)
        address = _extract_address(detail_html) if detail_html else None
        sub_url, expected_count = _sub_department_link(detail_html) if detail_html else (None, 0)

        departments: list[dict] = []
        if sub_url and expected_count:
            sub_html = _fetch(sub_url, f"deptlist_{safe_name}", force=force)
            if sub_html:
                _, departments = _parse_listing(sub_html)
                if len(departments) != expected_count:
                    logger.warning(
                        "%s: expected %d departments, parsed %d", ministry["name"], expected_count, len(departments)
                    )
        hierarchy.append({**ministry, "address": address, "departments": departments})
    return hierarchy


def slugify(code_or_name: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", code_or_name.upper())[:20]


def split_name_code(raw_name: str) -> tuple[str, str | None]:
    m = re.match(r"^(.*?)\s*\(([A-Za-z0-9&.]+)\)\s*$", raw_name.strip())
    return (m.group(1).strip(), m.group(2).strip()) if m else (raw_name.strip(), None)


def build_organizations(hierarchy: list[dict], *, stable_ids: dict[str, str]) -> list[dict]:
    """Converts the crawled hierarchy into Organization-shaped records. `stable_ids`
    maps a name substring to a pre-existing org id, so already-wired responsibility
    rules / seed data don't need to change when this is re-run."""
    orgs: list[dict] = []
    used_ids: set[str] = set(stable_ids.values())

    def make_id(prefix: str, code: str | None, name: str) -> str:
        base = slugify(code) if code else slugify(re.sub(r"\s+", "", name)[:15])
        candidate, n = f"ORG-{prefix}-{base}", 2
        while candidate in used_ids:
            candidate, n = f"ORG-{prefix}-{base}{n}", n + 1
        used_ids.add(candidate)
        return candidate

    def resolve_stable(raw_name: str) -> str | None:
        return next((oid for frag, oid in stable_ids.items() if frag in raw_name), None)

    today = date.today().isoformat()
    for ministry in hierarchy:
        raw_name = html_lib.unescape(ministry["name"])
        name_part, code = split_name_code(raw_name)
        full_name = name_part if name_part.lower().startswith("ministry") else f"Ministry of {name_part}"
        ministry_id = resolve_stable(raw_name) or make_id("MIN", code, name_part)
        used_ids.add(ministry_id)

        orgs.append({
            "id": ministry_id, "parent_organization_id": None, "name": full_name, "short_name": code,
            "organization_type": "MINISTRY", "level": "UNION", "jurisdiction_type": "NATIONAL",
            "jurisdiction_value": "India", "official_website": ministry.get("official_website"),
            "address": ministry.get("address"), "source": "IGOD", "source_url": ministry["detail_url"],
            "retrieved_at": today, "synthetic": False,
        })

        for dept in ministry.get("departments", []):
            draw = html_lib.unescape(dept["name"])
            dname, dcode = split_name_code(draw)
            dept_id = resolve_stable(draw) or make_id("DEPT", dcode, dname)
            used_ids.add(dept_id)
            orgs.append({
                "id": dept_id, "parent_organization_id": ministry_id, "name": dname, "short_name": dcode,
                "organization_type": "DEPARTMENT", "level": "DEPARTMENT", "jurisdiction_type": "NATIONAL",
                "jurisdiction_value": "India", "official_website": dept.get("official_website"),
                "address": None, "source": "IGOD", "source_url": dept["detail_url"],
                "retrieved_at": today, "synthetic": False,
            })
    return orgs


# Name-substring -> pre-existing org id, so responsibility_rules.json and
# seed_data.py (which reference these ids directly) keep working unchanged
# across re-runs of this ingestion.
STABLE_IDS = {
    "Communications (MoC)": "ORG-MOC",
    "Department of Telecommunications": "ORG-DOT",
    "Labour and Employment (MoLE)": "ORG-MOLE",
    "Housing and Urban Affairs (MoHUA)": "ORG-MOHUA",
    "Environment, Forest and Climate Change (MoEFCC)": "ORG-MOEFCC",
    "Home Affairs (MHA)": "ORG-MHA",
    "Road Transport and Highways (MoRTH)": "ORG-MORTH",
}


ORGANIZATIONS_NOTES = (
    "Two-layer model per CPGRAMS_AI_Government_Organisation_Data_Model.md, three honestly-distinguished "
    "provenance tiers. IGOD entries (all Union Ministries + Departments, with real ministry-department "
    "parent links) are live-crawled from igod.gov.in by app/seed/ingest_igod.py — every record carries "
    "its own per-organisation source_url and retrieved_at, not a shared listing-page URL (see "
    "docs/IGOD_DATA_INVESTIGATION.md). PROTOTYPE_KNOWLEDGE = real, well-known bodies not reachable via "
    "the Ministries/Departments crawl (a different IGOD category) and not independently re-verified. "
    "MODELED = prototype civic/field entities for the fictional demo city Rajanagar, built on real "
    "Indian administrative patterns but not a claim about any real jurisdiction's actual legal "
    "responsibility — IGOD has no municipal-level data, which is why this layer exists at all. One "
    "responsibility rule (national highways -> NHAI) is a genuine real-world fact, kept deliberately "
    "alongside the fictional-town rules so the registry documents which mappings are real vs. prototype."
)


def merge_into_organizations(igod_orgs: list[dict]) -> dict:
    """Merges freshly-crawled IGOD records into organizations.json, preserving
    every existing non-IGOD (PROTOTYPE_KNOWLEDGE / MODELED) entry untouched."""
    org_path = DATA_DIR / "organizations.json"
    existing = json.loads(org_path.read_text(encoding="utf-8")) if org_path.exists() else {"organizations": []}
    preserved = [o for o in existing.get("organizations", []) if o.get("source") != "IGOD"]

    merged = {"_notes": ORGANIZATIONS_NOTES, "organizations": igod_orgs + preserved}
    org_path.write_text(json.dumps(merged, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info(
        "Merged into organizations.json: %d IGOD + %d preserved (PROTOTYPE_KNOWLEDGE/MODELED) = %d total",
        len(igod_orgs), len(preserved), len(merged["organizations"]),
    )
    return merged


def run(*, force: bool = False, write_snapshot: bool = True) -> list[dict]:
    # Departments are collected via each ministry's own "Departments (N)"
    # sub-list (fetch_hierarchy below), not a separate top-level fetch —
    # that's what gives us the real parent-child link for free.
    all_ministries = fetch_full_listing("E002", "ministries", force=force)
    hierarchy = fetch_hierarchy(all_ministries, force=force)
    orgs = build_organizations(hierarchy, stable_ids=STABLE_IDS)
    logger.info(
        "Built %d organizations (%d ministries, %d departments)",
        len(orgs),
        sum(1 for o in orgs if o["organization_type"] == "MINISTRY"),
        sum(1 for o in orgs if o["organization_type"] == "DEPARTMENT"),
    )

    if write_snapshot:
        snapshot_path = DATA_DIR / "igod_snapshot.json"
        snapshot_path.write_text(json.dumps(orgs, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.info("Wrote snapshot to %s", snapshot_path)
    return orgs


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Refetch even if a cached response exists")
    parser.add_argument(
        "--write-organizations", action="store_true",
        help="Also merge the crawl result into organizations.json (preserving PROTOTYPE_KNOWLEDGE/MODELED entries)",
    )
    args = parser.parse_args()
    result = run(force=args.force)
    if args.write_organizations:
        merge_into_organizations(result)
