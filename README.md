# Claude job-search agent (v2)

A job-search agent that runs on a schedule in Claude (Cowork). It finds fresh postings while they still have few applicants, scores each one against a fact bank of what you have actually done, and builds a tailored CV and cover letter (PDF) only for roles worth applying to. It stays quiet when there's nothing new.

v2 replaces the email-alert pipeline from v1 (LinkedIn alert emails in Gmail + Indeed) with direct sources, adds a setup interview that writes one config file, and builds the CVs itself. See [CHANGELOG.md](CHANGELOG.md).

## What a run does
```
 LinkedIn (Apify, <10 applicants) ─┐
 hiring.cafe (Apify, career sites) ├─► normalize + dedupe ─► filter (tier, title, language)
 Indeed (Claude connector) ────────┘     (scripts)              (Claude, reads the JD)
                                                                      │
                     fact bank ──► score: Match /100 + 10-second test ◄┘
                                                                      │
          ┌────────────────────────┬──────────────────────────────────┤
          ▼                        ▼                                  ▼
  CV + cover letter PDF      near-miss list (60–69)          tracker row + project doc
  (score ≥ 70, ≤ 5/run)      "your call", never built        (dedupe for the next run)
          └──────────────► run summary + push notification (only when something is new)
```

## Pieces
| Piece | Path | What it is |
|---|---|---|
| Setup (the configuration screen) | [`skills/job-search-setup`](skills/job-search-setup/SKILL.md) | Interviews you and writes `config.yaml`: profile, **fact bank**, location tiers, sources, Apify, schedule, output. Creates the scheduled task. Re-run it to change any section. |
| Run | [`skills/job-pipeline-run`](skills/job-pipeline-run/SKILL.md) | One pass of the pipeline, driven by `config.yaml`. |
| Scoring + CV | [`skills/job-tailor-cv`](skills/job-tailor-cv/SKILL.md) | Duplicate check, Match Score, 10-second test, CV cycle (draft → compare → rate → improve), cover letter, PDF. Also works by hand: paste a JD. |
| Scheduled prompt | [`routines/pipeline-run.md`](routines/pipeline-run.md) | The few lines the scheduled task sends. All settings live in config. |
| Config | [`config/config.example.yaml`](config/config.example.yaml) | Every setting, commented. |
| Scripts | [`scripts/`](scripts) | Standard-library Python (+ PyYAML): Apify REST client, run planner, normalizer/deduper, tracker, setup check. |
| Fact bank template | [`templates/fact-bank.example.md`](templates/fact-bank.example.md) | Structure for your claims and their scope notes (fictional example). |
| Docs | [`docs/`](docs) | [Apify setup and cost](docs/apify-setup.md), [sources](docs/sources.md), [privacy](docs/privacy.md), [example setup session](docs/example-setup-session.md). |

## Set it up (about 30 minutes)
1. **Folder.** Create a folder on your computer, e.g. `Job Search`, and unzip this repo into it (so `scripts/`, `config/`, `templates/` and `docs/` sit inside). Connect it to Claude (Cowork) with "Add folder".
2. **Project.** Create a Claude Project for the search (the fact bank and evaluations live there).
3. **Skills.** Download `job-search-setup.zip`, `job-pipeline-run.zip` and `job-tailor-cv.zip` from the latest release and add each one as a skill in Claude's skill settings (if your organization allows custom skills). Or zip each folder in `skills/` yourself.
4. **Connectors.** Indeed (free); Apify (optional, paid, see below).
5. **Run setup.** In a Cowork conversation in that Project, say "set up my job search". The setup skill takes it from there and ends with a test run.

Requirements: Claude with Cowork, scheduled tasks and the desktop app (runs use your computer's shell and write PDFs to your folder); Python 3.9+ with PyYAML on that computer (`python3 -m pip install --user pyyaml`).

## Apify: yes or no?
LinkedIn and hiring.cafe need Apify; Indeed doesn't.
- **No Apify:** Indeed only. Free; fewer and older postings, no applicant-count filter.
- **Apify:** about $0.25–0.40 per full run, ~$15–35/month at 3 runs a weekday depending on how many searches you configure; you set a hard monthly cap. Setup walks you through account, token, spending cap and a test call. Details: [docs/apify-setup.md](docs/apify-setup.md).

## Design choices
- **One source of truth.** CVs may only use facts in the fact bank, including its scope notes ("designed, not live", "executed by Engineering") and a NEVER CLAIM list. The setup interview confirms each claim with you; a parsed CV is a draft, not a fact bank.
- **No score without the JD.** A role whose description couldn't be read is listed, never scored.
- **Blunt scoring, high bar.** CVs only at Match ≥ 70 (configurable per tier). 60–69 is listed as a near-miss for you to decide. Most roles come back below 60, and that is what saves you time.
- **Scripts for the mechanical work, Claude for judgement.** Dedupe, title keywords, dates and stated language requirements are code; geography restrictions, the real JD language and scoring are Claude.
- **Least privilege.** No email access at all in v2. Never browses or logs in to LinkedIn. Never applies or submits forms. The Apify token stays in a local file Claude never prints. See [PERMISSIONS.md](PERMISSIONS.md).
- **Quiet when there's nothing to say.**

## Privacy
Your `config.yaml`, fact bank, tracker, CVs and `secrets/` describe you. They never go in this repo: `.gitignore` excludes them. Read [docs/privacy.md](docs/privacy.md) before you fork and push.

## Known limits
- Third-party Actors can change their input schema or break; runs then report the error and continue with the other sources.
- The Apify connector in Claude sometimes fails to connect at session start; `mode: auto` falls back to the REST script.
- Salary information is shown for context only and never used to filter or rank.

## License
MIT. See [LICENSE](LICENSE).
