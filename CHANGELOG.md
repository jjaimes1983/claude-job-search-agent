# Changelog

## v2.0 — 2026-11
- **Sources:** LinkedIn and hiring.cafe through Apify Actors (LinkedIn filtered to postings with fewer than 10 applicants), Indeed through the Claude connector. LinkedIn alert emails in Gmail are no longer used, so the agent needs no email access.
- **Setup skill** (`job-search-setup`): an interview that writes `config.yaml`: profile, fact bank (confirmed claim by claim), location tiers, sources, Apify, schedule, output. It creates the scheduled task.
- **Config-driven run skill** (`job-pipeline-run`) replaces the long, hand-edited routine prompt. The scheduled prompt is now a few lines.
- **Builds CVs and cover letters** as PDF for roles at Match ≥ 70 (per-tier gates), up to 5 per run; 60–69 listed as near-misses.
- **10-second test** added to scoring: what a recruiter sees in a skim (title, level, domain recency, eligibility, salary), separate from the Match Score.
- **Scripts:** Apify REST client with dotted-field projection and batch start/wait, run planner with cost estimate, normalizer/deduper, local JSONL tracker, setup check.
- The scoring/CV skill is renamed `job-tailor-cv` so installing it never overwrites a personal `tailor-cv` skill.
- Apify connector outages handled: `mode: auto` falls back to the REST script; a failed run widens the next LinkedIn window.

### Found in the first test (fictional user + one day of real data)
- Title filter: plain "product" kept Production Planner, Product Controller, Product Architect; now role patterns in 6 languages.
- Postings in cities outside every tier are dropped before Claude reads them.
- Dedupe merged "Senior PM (Enterprise)" with "Senior PM (Licensing & Billing)"; parentheses now kept, gender markers dropped.
- Scoped Apify tokens can't read the account endpoint; ping checks the two Actors instead.
- One scheduled task per run (a cron line can't hold different minutes); dry-run mode; hiring.cafe labels need `City, Region, CC`.

## v1.0 — 2026-10
- Screening from LinkedIn alert emails (Gmail) and Indeed, shortlist only, CVs on request. Kept in `legacy/` for reference.
