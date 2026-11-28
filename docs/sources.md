# Sources

## LinkedIn (Apify: bebity/linkedin-jobs-scraper)
- Input: titles × locations, `publishedAt` (`r86400` 24 h, `r604800` 7 days, `r2592000` 30 days only), `under10Applicants`, `workTypes` (`2` = remote), `contractTypes`, `experienceLevels`.
- `rows` applies per title × location pair, not per search.
- The only applicant filter is the under-10 switch.
- Terms of service: automated collection of LinkedIn data is against LinkedIn's user agreement. The agent never logs in or browses LinkedIn; it only reads what the Actor returns. Decide for yourself whether to turn this source on.
- Many "new" postings are reposts; the tracker dedupe and the posted date catch most of them.

## Indeed (Claude connector)
- No Apify, no cost. Connect Indeed in Claude's connectors.
- Rate-limited: around 12 parallel calls triggered it. Keep `batch_size` at 6 with a 20 s pause; the morning run does the sweep, other runs skip it.
- Results aren't date-sorted: keep only yesterday/today.

## hiring.cafe (Apify: memo23/apify-hiring-cafe-scraper)
- Aggregates company career sites (Ashby, Greenhouse, Lever, SmartRecruiters, Workday, Teamtailor, join.com…), so it surfaces roles that never reach LinkedIn.
- Location labels must match hiring.cafe's own place names: a country name alone, or `City, Region, CC` with the region in the local spelling and a 2-letter country code. Tested working (Nov 2026): `Spain`, `Switzerland`, `European Union` (with `workplaceType: Remote`), `Amsterdam, North Holland, NL`, `Copenhagen, Capital Region, DK`, `Oslo, Oslo, NO`, `Lyon, Auvergne-Rhône-Alpes, FR`, `Valencia, Valencian Community, ES`. Tested returning 0: `Zurich`, `Amsterdam`, `Lyon`, `Zurich, Switzerland`, `Europe`.
- A city label also returns multi-city postings that list that city ("Bordeaux or Lille or … Lyon").
- `incrementalMode` + `watchStateKey` return only postings new or changed since the previous run with the same key; the first run of a key returns the whole `days_back` window.
- The keyword match is loose (marketing, engineering, sales…): normalize.py and the title filter remove most of it.
- `num_applies` counts only applications made through hiring.cafe, not the employer's total.
- The dataset's `fields` filter only works on top-level keys; `apify_rest.py items` projects dotted paths itself.

## Not in v2
- **InfoJobs**: has an official developer API that needs an app registration and OAuth; no Apify Actor was tested. Candidate for v3.
- **jobs.ch / jobscout24.ch / itjobs.ch** (Switzerland): worked in the author's personal pipeline (Apify Actors `santamaria-automations/jobs-ch-scraper` and `.../jobscout24-ch-scraper`; itjobs.ch often refuses automated fetching). Could be added as optional sources.
- **LinkedIn alert emails via Gmail**: the v1 method. Removed because it needs Gmail write access (a label) and couldn't read the job description.
