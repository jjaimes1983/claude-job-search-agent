---
name: "job-tailor-cv"
description: "Evaluate and tailor the candidate's CV against a job description: duplicate check, recruiter-style Match Score, 10-second test, then a full CV + cover letter cycle (draft, compare, rate, improve) built only from the fact bank. Use when a JD is pasted or linked, or when asked to score, compare or tailor a CV for a role."
---

# Evaluate + tailor a CV to a job description

## Sources (read fresh every run)
- `config.yaml` in the job-search folder (profile, languages, tiers, thresholds, output). If you can't reach it, ask for the user's name, languages and home city once and continue.
- **The fact bank**: the Project doc named in `context.fact_bank_doc`. It is the only source of claims. Read its version line and write "Fact bank: v<x>" in every doc you save. If it can't be read, stop before building anything and say so.
- Optional: the target-titles doc and the net-needs doc named in `context`.
Precedence: the fact bank's TITLE RULES and NEVER CLAIM list win over everything else; then this skill; then the target-titles doc.

## Naming
Everything saved is named `<Company Name> - <Job Title>`: employer as written in the JD (the agency only if the employer is undisclosed), the JD's exact title, path-breaking characters `/ \ : * ? " < > |` removed (`/` → `-`), ~80 characters max. Re-running the same company + title overwrites its doc and files.

## Location policy
Location is NOT part of the Match Score: never lower the score, flag a gap or change the verdict because of city, country or work arrangement, and never count "must be based in X" as a must-have. Relocation assistance is a bonus, never a requirement; when offered, add "Bonus: relocation assistance offered — <quote>" under the Verdict and in the tracker notes. If the JD states a work-authorization or sponsorship condition, add "Check: <quoted condition>"; don't guess eligibility. Language requirements are skills and count normally. Location does count in the 10-second test, which models what a recruiter sees.

## Phase 0 — Already reviewed?
Identify company, exact title, job-board id and posted date. Search the Project's `applications/` docs (project_search with company and title), and the tracker (`tracker.py seen <company> <title> <id>`, or the tracker artifact). Same id, or same company with the same or close title, is a match: report the earlier date, score, verdict, status and files in 3–5 lines and stop (in a scheduled run: note "already evaluated" and move on). Flag postings older than 30 days or "Reposted"; stop if visibly closed.

## Phase 1 — Recruiter analysis (be blunt; do not inflate)
1. **Match Score /100** on hard requirements and transferable skills (no location). One-line basis: must-haves met / partial / missing. Missing hard requirements (years in a domain, a language, a degree, a certification) cap the score. Design, assessment or preparation work in the fact bank never counts as implementation experience.
2. **10-second test /10** — Pass 2 / Warn 1 / Fail 0 each:
   - Title: last title and CV title line in the JD's title family (Warn for adjacent families, Fail for a different one).
   - Level: JD years/level vs the candidate's years (Fail when far below, or a Director/Head with a large team they never had).
   - Domain recency: JD domain matches their last ~4 years or `profile.niche_keywords` (Warn adjacent, Fail none).
   - Eligibility: Pass for tier A; Warn for relocation with no stated barrier; Fail for a stated local-only, right-to-work or language condition they don't meet.
   - Salary: Pass when a stated band covers `profile.target_salary`; Warn when none; Fail when the band tops out clearly below it.
   One line, e.g. "10-second test: 6/10 — Title ✔ · Level ✘ (asks 3+ yrs) · Domain ~ · Eligibility ✔ · Salary ~", then **Apply?** — "Apply" / "Apply with care: <reason and how to pre-empt it>" / "Probably skip: <reason>".
3. **Top 5 priorities**, each with the quoted JD phrase.
4. **Fit & gaps** per core requirement: Match / Partial / Gap, naming the fact-bank bullet.
5. **Red flags** (3) a hiring manager sees in 10 seconds, each with how the CV or letter can pre-empt it, or "can't be fixed".
6. **Verdict**: Strong match / Stretch / Poor fit + one or two straight sentences. Bonus and Check lines here.
7. **Suggested form answers**: salary (inside a stated band; else `profile.target_salary`, flexible), notice period, relocation (yes for non-home roles), right to work — the candidate answers this themselves.
Also state the cluster tags chosen and any fact-bank title rule that applies.

## Phase 2 — Full CV cycle (always all four steps)
**2a Draft** — follow the fact bank's CV FORMAT RULES and TITLE RULES exactly.
1. Header from the fact bank; title line mirrors the JD title only if it honestly matches. Outside the home city: location line `<home city> · Open to relocation` (or `Relocating to <city>` if the user said so).
2. PROFESSIONAL SUMMARY: one variant, first sentence = title → years → core functions; lightly rewritten for the top 5 priorities; ~5 lines.
3. Skills: universal + cluster lines, reordered and reworded to the JD's wording; ~10–13 items.
4. Experience: role headers on one line, most recent first; bullets from the matching clusters, most relevant first; rephrase for JD vocabulary without changing the claim.
5. Key achievements (3–5) and optional AI/innovation section only when the role calls for it.
**2b Compare** — must-haves and top ATS keywords, covered/missing: "X/Y must-haves, A/B keywords".
**2c Rate** — CV rating 1–10 (10 = every must-have the fact bank honestly supports is evidenced, in the JD's words, readable in seconds). The Match Score never moves.
**2d Improve** — edits using only fact-bank facts; list gaps wording can't fix; apply, run the Writing style check, re-run 2b–2c once; record before → after rating and coverage, and which red flags are now pre-empted.

## Writing style (CV and cover letter)
Write the way the candidate would explain their work across a table: plain verbs ("built", "wrote", "set up", "cut"), what they did, for whom, what changed, with the real number if there is one. Banned: spearheaded, leveraged, orchestrated, championed, synergy, cutting-edge, robust, seamless, dynamic, passionate, results-driven, proven track record, fast-paced, "I am excited to apply", "I am writing to express my interest", "in today's … landscape", stacked adjective triplets, rhetorical questions, em dashes as a tic. Vary sentence length; most bullets one or two lines; at most one "-ing" opener per section; a JD keyword only where a fact backs it. Cut any line they couldn't defend in an interview.

## Cover letter (whenever a CV is built)
One page, ~250–350 words, in the JD's language; the hiring manager by name if given, else "Dear Hiring Team". Why this role (one specific, true point) → 2–3 short paragraphs evidencing the top priorities → pre-empt the main fixable red flag (including overqualification: say plainly why they want this role) → close. Not in the home city: state plainly they are willing to relocate to <city>; fully remote: they work remotely from <home city>. Never make the application conditional on relocation help. Never mention family.

## Hard rules
- Never invent metrics, tools, certifications, scope or years. Only fact-bank facts; respect every scope note and the NEVER CLAIM list.
- Designed / assessed / prepared work stays that way: never "implemented", "launched", "live" or "shipped".
- Team outcomes are credited to the team ("made the case… executed by Engineering").
- Remove all tags, internal notes and placeholders from the output.
- Single column, no tables, icons or text boxes, standard fonts; CV ≤ 2 pages, cover letter 1 page.
- Output is PDF only (`pdf` skill), real selectable text. Never create .docx files.

## Save and track
- Project doc `applications/<Company> - <Title>.md`: date, fact-bank version, JD source and id, posted date, full Phase 1, and if Phase 2 ran: filenames, rating before → after, coverage, edits, unfixable gaps, remaining red flags, Status line (Evaluated / CV built / Applied / Closed / Skipped). Keep any Status the user set by hand.
- Tracker row (`tracker.py upsert`): company, role, job_ids, reviewed, score, ten_sec, tier, verdict, status (`evaluated`, `skipped`, `cv_ready`; never overwrite applied/rejected/closed/in_process/no_response), channel, url, notes (main gap, posting age if old, relocation assistance, Check lines), next.
- **Log an application** when the user says they applied: status `applied`, date, ATS (from the confirmation email or apply URL), and the form answers they gave (ask once if they didn't say).

## Files
Filenames `<Name>_CV_<Company> - <Title>.pdf` and `<Name>_Cover_Letter_<Company> - <Title>.pdf`. Send each with SendUserFile, then write it into the job-search folder's CV folder with `device_commit_files` and check it with `device_list_dir`. If the computer is unreachable, keep the attachments and say so. Don't print the full CV in chat.
