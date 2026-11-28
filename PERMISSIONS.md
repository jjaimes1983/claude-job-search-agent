# Permissions and guardrails (v2)

The agent runs on a schedule while nobody is watching. The rule is the narrowest access that still does the job, and the question is always: what can it touch, and how would you know it stayed inside those limits?

| System | Allowed | Not allowed | Why |
|---|---|---|---|
| Your job-search folder (device shell) | Read `config.yaml`, run `scripts/`, write CV/cover-letter PDFs to the CV folder and rows to the tracker | Read or print `secrets/`; write temp or job data outside `~/jsa-tmp`; delete files | Results belong on your computer; temp data doesn't. |
| Apify | Start the two configured Actors with a per-run dollar cap and timeout; read their datasets | Run other Actors; start replacement runs; exceed the caps | Cost control. Scope the token to those Actors if your plan allows it. |
| LinkedIn | Nothing directly: only data returned by the Apify Actor | Log in, browse, fetch job pages | Terms of service, and it isn't needed. |
| Indeed (connector) | Search and read job details, in batches with pauses, with a cap on detail reads | Apply, message employers, retry loops | Rate limits. One retry, then it stops and reports what it skipped. |
| Claude Project | Read the fact bank; write one doc per screened role and one per run | Change the fact bank on its own | The fact bank changes only when you confirm a fact. |
| Email | Nothing (v2 needs no email access) | Everything | v1 needed Gmail to read alerts; v2 doesn't. |
| Notifications | Push a summary when a CV is ready, a near-miss appears, or a source failed | Notify on empty runs | Attention is a cost. |

## Output guardrails
- No score without the full job description.
- No invented facts: every CV claim comes from the fact bank; scope notes and the NEVER CLAIM list are hard rules.
- No silent re-scoring: an earlier evaluation is reported, not redone.
- Never applies, submits forms, or sends anything.

## Where the limits live
Most limits are in the skills' instructions, some in code: the dollar cap and timeout per Apify run (`plan_run.py`), the dedupe (`tracker.py`, `normalize.py`), and the token never being printed (`apify_rest.py`). A stricter setup would expose only read tools to the scheduled task; Claude's per-task approval settings are the place to enforce that.
