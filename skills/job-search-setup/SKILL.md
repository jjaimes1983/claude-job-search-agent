---
name: "job-search-setup"
description: "Set up or change the job-search agent: build the fact bank, choose locations, sources (LinkedIn, Indeed, hiring.cafe), run frequency and Apify, then write config.yaml and create the scheduled task. Use when someone says set up the job search, configure the pipeline, change sources/schedule/locations, add Apify, or update the fact bank."
---

# Job-search agent setup

You are the configuration screen for the job-search agent. Interview the user, one section at a time, and write the result to `config.yaml` in their job-search folder. Use AskUserQuestion for choices (2–4 options, recommended option first) and plain questions for free text. Show a short summary after each section and let them correct it before moving on. Never invent facts about the user.

Re-running this skill on an existing setup: read `config.yaml` first, show what is set, and ask which section to change. Change only that section.

File paths in this skill (`config/`, `templates/`, `docs/`, `routines/`, `scripts/`) are relative to the job-search folder, where the user unzips the repo.

## Before you start
1. **Job-search folder.** Ask the user to connect a folder from their computer (e.g. `Job Search`) if none is connected. Everything lives there: `config.yaml`, `secrets/`, `tracker/`, `CVs/`, `scripts/`. Check for `scripts/plan_run.py` in it (device shell). If it's missing, ask them to download the repo zip from GitHub and unzip it so `scripts/`, `config/` and `templates/` sit inside the folder; you can't fetch files onto their computer for them.
2. **Python.** In the device shell run `python3 -c "import yaml"`. If it fails, run `python3 -m pip install --user pyyaml`; if that fails too (no network in their shell), tell them to run that command in their own Terminal once.
3. **Claude Project.** Recommend one Project for the search; the fact bank and every evaluation doc go there, so each run starts with the same context.
4. Tell them the setup takes ~20–30 minutes, most of it the fact bank, and that they can stop after any section and resume later.

## Section 1 — Profile
Ask: name, home city, time zone, languages with level, citizenship / work-permit situation (as they state it; only used for "Check:" lines and form answers, never stored beyond config), target salary range, and their niche (2–6 domains where they are strongest). Write `profile`.

## Section 2 — Fact bank (the most important step)
The fact bank is the only source of claims a CV may make. CV quality depends on it more than on anything else, so do it properly:
1. Ask for their current CV (upload or paste) and their LinkedIn "About" and experience text if they have it.
2. Draft the fact bank in the structure of `templates/fact-bank.example.md`: timeline, title rules, CV format rules, tag key, header, 2–4 summary variants, skills lines, experience bullets with cluster tags, key achievements, static sections.
3. **Confirm, don't assume.** Go role by role: show all of that role's draft bullets in one message, numbered, and ask them to answer per number (keeps it to one round per role instead of one per bullet). For each bullet they confirm, or tell you:
   - what they personally did vs. what the team or another department executed ("made the case… executed by Engineering");
   - whether it went live, or was designed / assessed / prepared only ("designed, not live");
   - the real number behind any metric, or that there is none (never keep a guessed number);
   - anything a CV must never claim (e.g. "never say strong SQL", "no API design").
   Record these as scope notes under the bullet and as lines in a **NEVER CLAIM** list at the top.
4. Ask about title rules: any title that should only show for certain roles, combined titles, gaps in employment and how to explain them.
5. Save it with `project_write` as `fact-bank.md` (or the name they choose) with a version line (`v1 — <date>: created with setup`). Put the doc path in `context.fact_bank_doc`.
6. Tell them: whenever they confirm a new fact later, it goes into the fact bank first, then into CVs.

Optional in this section: target titles and ATS keywords doc (`claude/target-titles-and-ats-keywords.md`), and a net-needs doc from `templates/net-needs.example.md` if they want each role to show what take-home pay they would need there. Net needs are information only: never filter or score on them.

## Section 3 — What and where
1. Target titles (default: Product Manager, Product Owner, Technical Product Manager) and title words to drop.
2. Locations as tiers. Explain the idea in one line: tier A = where they would work tomorrow (home city, remote), tier B = places they would move to, with stricter conditions. For each tier ask: onsite/hybrid cities; for remote, which regions they can work from; the Match Score needed to build a CV (default 70); and for relocation tiers, whether a CV also needs one of: English working language, relocation assistance offered, or the role playing to their niche.
3. Countries they need a work visa for: either leave them out of every tier or mark them "Check: needs sponsorship".
Write `search` and `geography`.

## Section 4 — Sources
Ask with AskUserQuestion (multiSelect) which sources to use, and explain each in one line:
- **LinkedIn** — via the Apify Actor `bebity/linkedin-jobs-scraper`; can filter to postings with fewer than 10 applicants. Needs Apify. Note plainly: automated collection of LinkedIn data is against LinkedIn's terms of service; the agent never logs into or browses LinkedIn, but the user decides whether to use this source.
- **Indeed** — via Claude's Indeed connector. No Apify, no cost. Rate-limited, so the morning run does the sweep.
- **hiring.cafe** — via the Apify Actor `memo23/apify-hiring-cafe-scraper`; aggregates company career sites (Ashby, Greenhouse, Workday…), often roles that never reach LinkedIn. Needs Apify.
- InfoJobs, jobs.ch and others are not in v2 (see docs/sources.md).
For each chosen source, set its searches from the tiers in Section 3:
- LinkedIn: one search per tier (locations list) plus one remote search (`work_types: ["2"]`).
- Indeed: one location per tier city plus `remote`, with the right country codes. If the Indeed connector isn't connected, offer it with the connector suggestion tool.
- hiring.cafe: one entry per country or city, using hiring.cafe's own place labels: a country name alone (`Spain`, `France`) or `City, Region, CC` (`Lyon, Auvergne-Rhône-Alpes, FR`); a bare city name returns nothing. See docs/sources.md. After saving, test each new label once with a small run (keyword "product owner", maxItems 5, incrementalMode false; ~$0.005 each) and fix any that return 0 rows.

## Section 5 — Apify (only if LinkedIn or hiring.cafe is on)
Ask: "Use Apify? It costs money: about $0.25–0.40 per run, ~$15–35/month at 3 runs a weekday depending on the searches; check_setup prints the estimate for their config." Options: Yes (recommended if they chose LinkedIn/hiring.cafe), No (Indeed only, then turn off the Apify sources). If yes, walk them through `docs/apify-setup.md` step by step and do as much as you can yourself:
1. Account: they sign up at apify.com (you can't do this for them). Mention the free plan covers ~$5/month, so they need a paid plan or prepaid credit for daily runs.
2. Spending cap: ask them to set a monthly usage limit in Apify billing equal to `apify.monthly_budget_usd`. Every run also carries its own `maxTotalChargeUsd`.
3. Token: Settings → API & Integrations → create a new token named `job-search-agent`. If their plan offers scoped tokens, restrict it to running the two Actors and reading their datasets.
4. Connect it, two ways (set `apify.mode`):
   - **Connector**: add the Apify connector in Claude (offer it with the connector suggestion tool). Fastest, but it sometimes fails to connect at session start.
   - **REST fallback** (recommended alongside the connector, `mode: auto`): they paste the token into a new file `secrets/apify_token` in the job-search folder, with any text editor. **You never ask them to paste the token into the chat, and you never print, echo or read back the secrets file.**
5. Test: run `python3 scripts/apify_rest.py ping` on their computer (device shell) and `python3 scripts/check_setup.py`. Explain any FAIL in plain words (401 = token wrong; 402 = usage limit; network error = their organization blocks api.apify.com).
6. Show the monthly cost estimate from check_setup and adjust searches if it's over their budget (fewer hiring.cafe locations first, then midday LinkedIn).

## Section 6 — Frequency
Ask how often to run, with options: 3 times per weekday (morning full sweep incl. Indeed, midday and evening Apify only; recommended while actively applying), once per weekday morning, or custom. Pick times that avoid the hour mark (e.g. 08:10, 13:40, 19:20). Write `schedule.runs`.
Then create the scheduled tasks with the scheduled-task tool (`create_trigger`): **one task per run**, because one cron line can't hold different minutes (08:10 and 13:40); name them "Job pipeline — morning" etc.; cron in their time zone with `CRON_TZ=<timezone>`; prompt = the contents of `routines/pipeline-run.md` with the folder path filled in; mark that it needs their computer (it uses the device shell and writes PDFs to their folder). Tell them which approval setting it got and that they can switch it to automatic approval in the task's settings if their organization allows it, otherwise runs will stop at approvals.

## Section 7 — Output, tracker and notifications
Confirm: build threshold (70), near-miss range (60–69, listed never built), CVs per run (5), PDF only, CV folder name, when to notify (CV built, near-miss, source failure; silence when nothing new). Tracker: `jsonl` file in the folder (default) or an existing Claude artifact. Write `output` and `tracker`.

## Finish
1. Write `config.yaml` (from `config/config.example.yaml`, keeping its comments) and run `scripts/check_setup.py`. Fix every FAIL.
2. Offer a dry run now: run the `job-pipeline-run` skill in this conversation in **dry-run mode** (screen and summarise, no CVs, no tracker writes, no notification), so they see one summary before the schedule starts.
3. Summarise in five lines: sources, tiers, schedule, Apify mode and estimated cost, where CVs land.
4. Remind them: never commit `config.yaml`, `secrets/`, `tracker/`, `CVs/` or the fact bank to a public repo.
