# IGOD Data Acquisition Investigation

**Date:** 2026-08-23 (initial investigation and first pass); revised same day after a deeper pass
requested explicitly to make the government-organisation layer "full."

## Summary

There is no official API or bulk-download for IGOD. There **is**, however, a full, respectfully-crawlable
programmatic path to every Union Ministry and Union Department record, including the real
ministry→department parent-child graph — this was missed on the first pass (see "What the first pass
got wrong" below) and found by actually fetching the raw HTML instead of relying on a summarized fetch.

The final registry contains **115 organisations**: all **53 real Union Ministries** and all **50 real
Union Departments** (with real parent links), live-crawled from igod.gov.in, plus **12** entries that
IGOD cannot provide (2 real-but-not-independently-verified bodies, 10 modeled prototype civic bodies) —
see "Two-layer separation" below for why those 12 exist and are handled differently.

## What was checked

| Question | Finding |
|---|---|
| Official API? | **No.** No developer portal, no OpenAPI/REST endpoints. |
| Official bulk download/export? | **No.** No CSV/JSON/XML export links anywhere in the directory. |
| `robots.txt` | `User-agent: *` / `Disallow: /docs/` — only `/docs/` is disallowed. No crawl-delay, no sitemap directive. |
| Pagination | **Exists and is simple**: `/ug/{category}/organizations?page=N`. The initial WebFetch-based investigation reported "only 25 of 53 shown" — that was an artifact of WebFetch summarizing the page through a small model, not a real limitation of the site. Fetching the raw HTML directly (`curl`) and testing `?page=2`/`?page=3` confirmed the full paginated set is served cleanly, 25 per page. |
| Per-organisation detail pages | `https://igod.gov.in/organization/{opaque-id}` — the id is only discoverable by first crawling a listing page (as expected), but each ministry's detail page additionally links to its own `.../E003/list` sub-page listing exactly the departments under it, by name and detail link — this is the real parent-child graph, not an inferred one. |
| Categories available | Apex Bodies, Union Government, State/UT Government, Legislature, Judiciary, Districts, Indian Missions Abroad, plus a sector taxonomy. Only Union Ministries (E002) and Union Departments (E003) were crawled — see scope note below. |
| Ministries → Departments linkage | **Fully captured.** All 53 ministries crawled; 50 of the 53 department links reported by IGOD's own "Departments (N)" counters were parsed and matched exactly (0 discrepancies after fixing a parsing bug — see below). |
| State/local government bodies (municipal corporations, PWD, electricity/water boards, traffic police) | **Still not present at the required granularity.** This has not changed: IGOD's Union Ministries/Departments categories have no municipal-level implementing agencies, which is what the demo scenario (road dug up for telecom work) actually needs. See "Two-layer separation." |
| CAPTCHA / auth / anti-bot | None encountered on any of the ~160 requests made (53 ministry listing/detail pages + 53 department-sublist pages + 5 paginated listing pages), across two crawl sessions. |

## What the first pass got wrong, and the correction

The original investigation (see git history) concluded a live scraper was "fragile and a poor use of
hackathon time for marginal benefit" and fell back to a small, hand-curated set of ~9 real
ministries/departments. That conclusion was based on:
1. WebFetch reporting only 25 of 53 ministries visible — **this was WebFetch's own summarization
   truncating the page**, not a real site limitation. The raw HTML contains a clean, working
   `?page=N` parameter.
2. An assumption that per-organisation detail pages were needed to get real data — **the listing
   pages alone already carry name + official website**, and each ministry's own detail page links
   directly to its exact department sub-list, so no opaque-ID guessing was ever required.

Once directly re-investigated (fetching raw HTML via `curl` instead of a summarized WebFetch, per an
explicit request to make the org-data layer "full"), a complete, accurate crawl of all 53 ministries +
50 departments took **~160 polite, rate-limited requests over a few minutes**, not the open-ended
per-organisation crawl originally assumed to be impractical. The lesson: verify against the raw
response before concluding a data source can't be crawled.

### A real bug found and fixed during this crawl

The last entry in any listing page has no following sibling `<div class="search-row">` to bound its
own markup against — a naive per-row regex applied to "from this row to end of file" can bleed into an
unrelated same-page sidebar widget (IGOD's "New Additions" panel reuses the same `class="search-title"`
CSS class on unrelated external links). This silently mislabeled one department ("Department of Urban
Development" was reported as "National Feeder Monitoring System", an unrelated Ministry of Power
portal link from the sidebar) before being caught by an explicit before/after audit of every parsed
name against suspicious keywords. Fixed by bounding each row to the nearest of a character cap or the
next known section marker (`post-widget`, `<h3>`, etc.). Every one of the 50 department links now
matches IGOD's own reported count with zero discrepancies.

## Acquisition method used

**Programmatic ingestion** (Option B, `CPGRAMS_AI_Government_Organisation_Data_Model.md` §13) —
`backend/app/seed/ingest_igod.py`. Reusable and re-runnable:

- Fetches `/ug/E002/organizations` across all pages (`?page=N`) → all 53 ministries.
- For each ministry, fetches its detail page (address) and its `.../E003/list` sub-page (its real
  child departments) → 50 departments with correct parent links.
- Every raw response is cached to `app/data/government/raw_cache/` and reused on rerun (`--force` to
  refetch) — this is the resume/checkpoint mechanism and what keeps reruns from re-hitting IGOD.
- A clear, identifying User-Agent; ~1 request/second; retries with backoff; every failure logged and
  skipped rather than aborting the crawl.
- Output: `app/data/government/igod_snapshot.json`, then merged into `organizations.json` — each
  record keeps its own real `source_url` (not a shared listing-page URL) and `retrieved_at`.

Run it yourself: `cd backend && python -m app.seed.ingest_igod` (add `--force` to bypass the cache).

### Scope note — why only Ministries + Departments

IGOD also lists Apex Bodies, State/UT Government, Legislature, Judiciary, Districts, and Missions
Abroad. Union Ministries + Departments were prioritized because they're what
`CPGRAMS_AI_Government_Organisation_Data_Model.md` itself cites as the key IGOD facts ("53 Union
Ministries and 50 Union Departments"), and because — per the two-layer separation below — none of
IGOD's other Union-level categories would add a municipal-level implementer either. Extending the same
script to the other categories is mechanical (same pagination/detail-page pattern) but was left out to
keep the crawl scoped to what's actually load-bearing for this PoC.

## Two-layer separation (unchanged from the original investigation, still correct)

- **Government Organisation Registry** (`organizations` table, 115 rows) — three honestly-distinguished
  provenance tiers:
  - `IGOD` (103 rows): all 53 real Union Ministries + all 50 real Union Departments, live-crawled with
    per-organisation `source_url` and `retrieved_at: 2026-08-23`.
  - `PROTOTYPE_KNOWLEDGE` (2 rows: EPFO, NHAI): real, well-known bodies that sit under a different IGOD
    category (subordinate office / statutory body, not "Department") and so aren't reachable via this
    crawl; not independently re-verified this session.
  - `MODELED` (10 rows): prototype civic/field bodies for the fictional demo city "Rajanagar" —
    Municipal Corporation, Electricity Distribution Office, Traffic Police, a fictional telecom
    infrastructure licensee, and the state-level directorates a real federal structure would put above
    them. These exist because **IGOD fundamentally has no municipal-level data**, and the flagship demo
    scenario (a road dug up for telecom cable work) is owned by exactly this class of entity. No amount
    of additional IGOD crawling changes this — it is a real, structural gap in what IGOD covers, not a
    crawling limitation.
- **Grievance Responsibility Registry** (`responsibility_rules` table, 19 rows) — maps grievance
  categories to primary/supporting organisations, jurisdiction, and evidence requirements. IGOD data is
  never used to infer legal responsibility; one rule (national highways → NHAI) is a genuine
  well-established real-world fact, kept deliberately alongside the fictional-town rules so the
  registry documents which mappings are real determinations vs. hackathon prototype conventions.

## Known remaining gaps (honest, not hidden)

- Only 2 of IGOD's ~7 organisation categories were crawled (Ministries, Departments) — Apex
  Bodies/State-UT/Legislature/Judiciary/Districts/Missions Abroad are not ingested.
- The 103 real IGOD entries are almost entirely **registry context** — only 7 of them
  (Communications, Telecommunications, Labour & Employment, Housing & Urban Affairs, Environment,
  Home Affairs, Road Transport & Highways) are actually referenced by a responsibility rule. This is
  expected and correct (the demo's grievance categories are municipal-level, which IGOD doesn't cover),
  but it means most of the real data proves the two-layer design works rather than driving routing
  decisions directly.
- The `jurisdictions` table in the schema is defined but not populated/wired into the resolver; routing
  keys off a flat locality/district string match today, not a structured jurisdiction hierarchy.
