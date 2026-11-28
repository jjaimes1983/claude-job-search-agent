# Apify setup

LinkedIn and hiring.cafe are collected through [Apify](https://apify.com) Actors. Indeed doesn't need Apify. The `job-search-setup` skill walks you through this; this page is the same steps for reference.

## 1. Account and cost
1. Sign up at apify.com.
2. Cost with the default config (Nov 2026 observations, will vary):

| Run | Apify runs | Typical cost |
|---|---|---|
| LinkedIn search (bebity/linkedin-jobs-scraper) | 1 per search | $0.03–0.07 |
| hiring.cafe location × keyword (memo23/apify-hiring-cafe-scraper) | 1 each | $0.005–0.08 (first run of a new watch key is the most expensive) |
| One full run (3 LinkedIn + 6–12 hiring.cafe) | 9–15 | ~$0.25–0.40 |
| 3 runs per weekday | | ~$15–35 / month, depending on searches |

The free plan (~$5/month of usage) covers roughly a week of daily runs. `scripts/check_setup.py` prints an estimate for your own config.

## 2. Spending limits (do this before the first run)
- In Apify, Billing → set a monthly usage limit equal to `apify.monthly_budget_usd` in your config.
- Every run also has its own cap (`max_usd_per_run` per source, sent as `maxTotalChargeUsd`) and a timeout (15 min LinkedIn, 10 min hiring.cafe).

## 3. Token
1. Apify Console → Settings → API & Integrations → create a new token, name it `job-search-agent`.
2. If your plan offers scoped tokens, limit it to: run `bebity/linkedin-jobs-scraper` and `memo23/apify-hiring-cafe-scraper`, read their runs and datasets. Nothing else.
3. Save it in your job-search folder as `secrets/apify_token` (plain text, the token on one line). Create it yourself with a text editor. Don't paste the token into a chat, an email or a commit.
4. Rotate it (delete and create a new one) if it was ever shared or committed.

## 4. Connect: connector, REST, or both
| Mode | How | Pros | Cons |
|---|---|---|---|
| `connector` | Add the Apify connector in Claude's connector settings | No file on disk | Sometimes fails to connect at session start (seen: 5–80 min outages) |
| `rest` | `scripts/apify_rest.py` reads `secrets/apify_token` on your computer | Works whenever your computer is on | Needs the token file and api.apify.com reachable from your computer |
| `auto` (recommended) | Both: connector first, REST if the connector isn't there | Most reliable | Both set up |

## 5. Test
In your job-search folder:
```
python3 scripts/apify_rest.py ping      # OK token works; Apify user <you>
python3 scripts/check_setup.py          # every line PASS (WARN is fine)
python3 scripts/plan_run.py --mode morning --out /tmp/plan.json   # what a run will start, with cost
```
Errors: `401` token wrong or revoked · `402` usage limit reached · `403` token not allowed to run that Actor · network error = your organization blocks api.apify.com from Claude's shell on your computer (ask your admin, or use connector mode).

## 6. Things that changed under us before
- The Actors are third-party and can change input fields. If a run fails with an input error, check the Actor's page for the current schema and update `scripts/plan_run.py`.
- hiring.cafe location labels must match its own place names exactly (see `docs/sources.md`).
