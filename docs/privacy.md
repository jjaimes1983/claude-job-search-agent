# Privacy: what never goes in the repo

The agent works on some of the most personal data you have. Keep the code public and the data private.

| Never commit | Where it lives instead |
|---|---|
| `config.yaml` (name, city, salary, citizenship notes) | your job-search folder |
| `secrets/` (Apify token) | your job-search folder |
| The fact bank and target-titles doc | your Claude Project |
| Net-needs doc (household costs, income needs) | your Claude Project |
| `tracker/` (every company you looked at, scores, applications) | your job-search folder |
| `CVs/` | your job-search folder |
| Run summaries and per-role docs | your Claude Project |

`.gitignore` excludes all the local ones. Before every push:
```
git status --short            # nothing from the table above
git grep -n "apify_api_"      # must print nothing
```
If a token was ever committed, rotate it in Apify: deleting the file in a later commit does not remove it from history.

Examples in this repo use fictional people and companies. If you add a sample run, replace company names, scores and links, or use a run you are happy to show.
