# Example setup session (fictional)

What the `job-search-setup` skill looks like with a new user. Marta Ruiz is fictional: a Product Owner in Valencia, 8 years in payments. Trimmed; the real session takes ~30 minutes, most of it Section 2.

---

**Before you start**

> **Claude:** I can see your folder "Job Search", but `scripts/` isn't in it yet. Download the repo zip from GitHub and unzip it into that folder so `scripts/`, `config/` and `templates/` sit inside it, then tell me.
> **Marta:** Done.
> **Claude:** Python and PyYAML are installed on your computer, good. I'd also keep this search in one Claude Project ("Job Search"), so every run reads the same fact bank. About 30 minutes; you can stop after any section.

**Section 1 — Profile**

> **Claude:** Your name, home city, time zone, languages with level, and anything about work permits I should know?
> **Marta:** Marta Ruiz, Valencia, Spanish native, English and French professional. Spanish citizen.
> **Claude:** Target salary range, and 2–6 areas where you're strongest?
> **Marta:** €50–60k. Payments, cards, fraud, PSD2, open banking.
> **Claude:** Saved. Any JD that requires a language other than Spanish, English or French will be skipped.

**Section 2 — Fact bank** (the part that matters most)

> **Claude:** Upload your CV and paste your LinkedIn experience section.
> *(Marta uploads a 2-page CV.)*
> **Claude:** Here are the draft bullets for **Product Owner, Cards — Banco Ejemplo, 2021–2026**. Answer per number: confirm, or tell me what's different.
> 1. Led the migration of card processing to a new issuer processor, cutting authorisation latency 40%.
> 2. Implemented 3-D Secure 2 across web and app.
> 3. Built a fraud-rules dashboard used by the Risk team.
> 4. Managed a team of 7.
>
> **Marta:** 1: I wrote the requirements and ran the backlog; the vendor and our platform team did the migration. The 40% is from the vendor's report, I never measured it. 2: yes, live since 2023. 3: I specified it, Data built it. 4: no, it was a Scrum team of 7, nobody reported to me.
> **Claude:** Rewritten, with the scope notes I'll enforce:
> 1. Owned the backlog and requirements for the move to a new issuer processor; executed by the platform team and the vendor. *(Never "led the migration"; the 40% figure is the vendor's, so it's left out unless you can source it.)*
> 2. Delivered 3-D Secure 2 on web and app, live since 2023.
> 3. Specified a fraud-rules dashboard for the Risk team, built by Data. *(Never "built".)*
> 4. Product Owner for a Scrum team of 7. *(NEVER CLAIM: people management.)*
>
> Two more for your NEVER CLAIM list from your CV wording: "expert in SQL" (you said you read queries but don't write them) and "PSD2 compliance lead" (you said you took part in the programme). OK to add both?
> **Marta:** Yes.
> *(Same round for the two earlier roles; title rules: none; gap since 06/2026 explained as "sabbatical, then job search".)*
> **Claude:** Saved as `fact-bank.md` in the Project, v1. When you confirm a new fact later, it goes in the fact bank first.

**Section 3 — What and where**

> **Claude:** Titles: Product Owner and Product Manager? Anything to drop besides marketing, sales, design, engineering, analyst roles?
> **Marta:** Add "co-founder"; I keep seeing those ads.
> **Claude:** Tier A: Valencia onsite/hybrid, plus remote open to Spain, the EU or Europe; build a CV at Match 70+. Tier B: where would you move?
> **Marta:** Madrid or Lyon, only if they help with relocation or it's in payments.
> **Claude:** Tier B: Madrid and Lyon, CV at 75+ and only with relocation help or your niche. Everything else is skipped as geography.

**Section 4 — Sources**

> **Claude:** Which sources? LinkedIn (via Apify; can filter to fewer than 10 applicants; note that automated collection is against LinkedIn's terms, and the agent never logs in or browses LinkedIn), Indeed (free, Claude connector), hiring.cafe (via Apify; company career sites).
> **Marta:** All three.
> **Claude:** I tested your hiring.cafe locations with a 5-row run each: `Spain` returns rows, `Lyon, Auvergne-Rhône-Alpes, FR` returns rows, plain `Lyon` returns 0, so I used the long form.

**Section 5 — Apify**

> **Claude:** Apify costs money; with your searches I estimate ~$12/month at 2 runs a weekday. Steps: (1) sign up at apify.com; (2) Billing → set a monthly limit of $15; (3) Settings → API & Integrations → new token "job-search-agent", restricted to the two Actors if your plan allows it; (4) create `secrets/apify_token` in your folder and paste the token there. Don't paste it here.
> **Marta:** Done.
> **Claude:** `apify_rest.py ping`: OK scoped token; both Actors allowed. `check_setup.py`: all PASS.

**Section 6 — Frequency**

> **Claude:** 3 times per weekday, once per weekday morning, or custom?
> **Marta:** Morning and evening.
> **Claude:** Created two scheduled tasks, "Job pipeline — morning" (08:20) and "Job pipeline — evening" (18:40), weekdays, Madrid time, both needing your computer. They ask before acting, so a run will stop at an approval if nobody is there; you can switch them to automatic approval in each task's settings if your organization allows it.

**Section 7 — Output**

> **Claude:** CVs at 70+ (75+ for Madrid/Lyon), up to 3 per run, PDF, in `Job Search/CVs`. 60–69 listed for you, never built. Notifications only when a CV is ready, a near-miss appears or a source fails. OK?
> **Marta:** OK.

**Finish**

> **Claude:** Dry run now? It screens and summarises, without building CVs, writing to the tracker or notifying you.
> **Marta:** Yes.
> *(Summary: "Job pipeline — DRY RUN — 28 Nov (evening)", 17 candidates after filters, 6 JDs read, 1 near-miss, 0 at 70+.)*
