---
name: "job-pipeline-run"
description: "Run one pass of the job-search pipeline from config.yaml: collect fresh roles from LinkedIn/hiring.cafe (Apify) and Indeed, screen them with job-tailor-cv, build CV + cover letter PDFs for roles that pass the gate, update the tracker and send a summary. Used by the scheduled task; can be run by hand."
---

# Job pipeline run

Speed matters: the point is to apply while a posting has few applicants. Be blunt; never inflate scores. Nobody is watching a scheduled run, so never stop to ask questions: make the reasonable choice and say so in the summary.

`$JS` below is the job-search folder on the user's computer (in the device shell: `$HOME/mnt/<folder name>`). Run scripts there with `JSA_HOME="$JS" python3 "$JS/scripts/<script>"`. Keep temporary files in `$HOME/jsa-tmp/` (outside the connected folder); only finished PDFs and the tracker go in `$JS`.

**Dry run** (when asked for one, e.g. from setup): do Steps 0–4 and the summary only. No CVs, no tracker writes (skip `tracker.py upsert`), no project docs, no notification. Say "DRY RUN" in the summary title.

Hard limits for every run: never apply to a job, submit a form, or send, reply to or delete email; never open LinkedIn in a browser or log in to it; never print, echo or read back the Apify token or anything in `secrets/`.

## Step 0 — Read config and context
1. `cat "$JS/config.yaml"`. If it is missing, stop and tell the user to run the `job-search-setup` skill.
2. Load the `job-tailor-cv` skill and follow it for screening and building. Read the fact bank doc named in `context.fact_bank_doc` with the Projects tool (latest version; if it can't be read, screen only and build nothing, and say so). Read the optional target-titles and net-needs docs if set.
3. Decide the run: `TZ=<profile.timezone> date`, then the closest entry in `schedule.runs`. Its `sources` list is what this run uses.
4. Catch-up: if `schedule.catch_up_after_failed_run` is true and the previous run's summary doc says Apify was unavailable, pass `--catch-up`.

## Step 1 — Apify access (only if this run uses LinkedIn or hiring.cafe and `apify.enabled`)
- `mode: connector` or `auto`: ToolSearch "+Apify call-actor". If the tools load, use them (connector mode).
- `mode: rest`, or `auto` with no connector: `python3 "$JS/scripts/apify_rest.py" ping`. "OK" → REST mode.
- Neither works: retry the connector every ~90 s (Bash `sleep 90`) for up to ~35 min while doing Indeed. If still nothing, run without Apify and notify "Apify unavailable" (error text, retries, minutes) so they can rerun.

## Step 2 — Collect
1. **Plan**: `python3 "$JS/scripts/plan_run.py" --mode <run> [--catch-up] --out ~/jsa-tmp/plan.json`. It prints the Apify runs and the estimated cost.
2. **Start every Apify run at once.**
   - REST: `apify_rest.py start-plan ~/jsa-tmp/plan.json ~/jsa-tmp/runs.json`, then `apify_rest.py wait-all ~/jsa-tmp/runs.json 150`, repeated (each device-shell call lasts at most ~180 s) until ALL TERMINAL or 15 minutes since start. Never start a replacement run. A TIMED-OUT run is normal: use what arrived and mark it "partial".
   - Connector: `call-actor` per plan entry with waitSecs 0 and callOptions `{"maxTotalChargeUsd": max_usd, "timeout": timeout}`; poll with `get-actor-run`; fetch with `get-dataset-items` and save each dataset to `~/jsa-tmp/raw/<key>.json`.
3. REST: `apify_rest.py fetch-all ~/jsa-tmp/runs.json ~/jsa-tmp/raw`.
4. **Indeed** (if in this run's sources and connected): ToolSearch "+Indeed search_jobs". Search every title × `sources.indeed.locations`, at most `batch_size` calls per message then `sleep 20`. Keep postings dated yesterday or today (Mondays: also the weekend). Read at most `max_detail_reads` details, best title matches and niche employers first. On a rate limit, wait 60 s, retry once, then stop and note what was skipped. Save kept rows as a JSON list to `~/jsa-tmp/indeed.json`.
5. **Normalize and dedupe**: `normalize.py build ~/jsa-tmp/raw ~/jsa-tmp/candidates.json`, then `normalize.py add-indeed ~/jsa-tmp/candidates.json ~/jsa-tmp/indeed.json`. It drops duplicates, wrong titles, stale hiring.cafe rows, stated language requirements the user doesn't have, and anything already in the tracker, and prints one line per candidate with a `tier_hint`.

## Step 3 — Filter (your judgement)
For each candidate line:
- **Geography**: assign a tier from `geography.tiers` or skip as "geography". Read the JD for remote roles: remote restricted to a country the user can't work from is not remote for them. Multi-city postings take the best tier they list.
- **Title**: drop roles that aren't really product management/ownership (product marketing, sales, analyst, engineering IC, physical/industrial product, co-founder programmes). Don't drop for being junior or senior: the 10-second test flags that.
- **Language**: drop JDs written in, or requiring, a language not in `profile.languages` ("nice to have" is fine). Check the JD body, not the title.
- Never skip for lack of relocation assistance or for salary.
Read each surviving JD with `normalize.py show ~/jsa-tmp/candidates.json <n>`. If the description is empty, try the apply URL once with WebFetch; if that fails, list it as "JD not retrievable" and don't score it.

## Step 4 — Screen
For each JD read, run job-tailor-cv Phase 0 (already reviewed? skip and note) and Phase 1 compactly: Match Score with basis, 10-second test and Apply? line, top 5 priorities, key gaps, verdict, suggested form answers, "Check:" lines, relocation-assistance bonus. If a net-needs doc is set, add its 💶 line (information only; never gate or rank on it).
Save one project doc per screened role (`applications/<Company> - <Title>.md`) for 60+, and one run doc `applications/Pipeline screen <date> <run> - screened and skipped roles.md` with every screened and skipped role. Upsert every screened role to the tracker: write rows to `~/jsa-tmp/rows.json` and run `tracker.py upsert ~/jsa-tmp/rows.json` (status `evaluated` for 60+, `skipped` below; near-misses get `next: "Near-miss: your call"`).

## Step 5 — Gate
- Build a CV + cover letter when Match Score ≥ the tier's `build_threshold` (default `output.build_threshold_default`) and, for tiers with `build_requires_any`, at least one listed condition holds (english_working_language, relocation_assistance, niche).
- Scores in `output.near_miss_range`: no CV, ever; list them for the user to decide.
- At most `output.max_cvs_per_run` CVs, ordered by Match Score + 10-second score; the rest go under "Over the cap".

## Step 6 — Build (each gated role)
Run job-tailor-cv Phase 2 in full (draft → compare → rate → improve → re-check), then the cover letter. Build both as PDF with the `pdf` skill: single column, real selectable text, standard fonts; CV ≤ 2 pages, cover letter 1 page; never a .docx. Filenames `<Name>_CV_<Company> - <Title>.pdf` and `<Name>_Cover_Letter_<Company> - <Title>.pdf`. Send each with SendUserFile, write it to `$JS/<output.cv_folder>/` with `device_commit_files`, and check it landed with `device_list_dir`. Update the role doc and set the tracker row to `cv_ready`.

## Step 7 — Summary and notification
Title "Job pipeline — <date> (<run>)", then: Apply first (1–3 best roles), CVs ready, Near-miss, Tier-gated (no CV), Over the cap, Skipped (counted by reason; don't list hiring.cafe noise individually), Counts (Apify mode, per-source fetched → kept → screened, run times, partial runs, cost from `runs.json`, fact bank version).
Notify (PushNotification with `<routine_summary>`) per `output.notify`: lead with the CV count, or "N near-miss role(s) — your call" and the best one, or "Apify unavailable". If nothing scored in the near-miss range or above and every source worked, the whole summary is "Nothing new worth applying to this run." and there is no notification.
