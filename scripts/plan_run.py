#!/usr/bin/env python3
"""Build this run's Apify plan from config.yaml.

Usage:
  plan_run.py [--mode morning|midday|evening|auto] [--catch-up] [--out plan.json]

--mode auto (default) picks the configured run whose time is closest to now in
profile.timezone. --catch-up widens LinkedIn's window to 7 days (use it when the
previous run could not reach Apify). Prints the plan summary and an estimated cost.
Indeed is not in the plan: it runs through the Claude connector, not Apify.
"""
import argparse, datetime, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jsa_common import load_config, write_json  # noqa: E402

LINKEDIN_ACTOR = "bebity/linkedin-jobs-scraper"
HIRING_CAFE_ACTOR = "memo23/apify-hiring-cafe-scraper"
# Observed per-run costs (Nov 2026), for estimates only.
EST_USD = {"linkedin": 0.05, "hiring_cafe": 0.02}


def pick_run(cfg, mode):
    runs = cfg["schedule"]["runs"]
    if mode != "auto":
        for r in runs:
            if r["name"] == mode:
                return r
        names = ", ".join(r["name"] for r in runs)
        sys.exit(f"ERROR: no run named {mode} in schedule.runs (configured: {names}); use one of those or --mode auto")
    try:
        from zoneinfo import ZoneInfo
        now = datetime.datetime.now(ZoneInfo(cfg["profile"]["timezone"]))
    except Exception:
        now = datetime.datetime.now()
    mins = now.hour * 60 + now.minute
    return min(runs, key=lambda r: abs(int(r["time"][:2]) * 60 + int(r["time"][3:5]) - mins))


def slugify(s):
    """ASCII-only key (Apify key-value store keys must be ASCII): 'Lyon, Auvergne-Rhône' -> 'lyon-auvergne-rhone'."""
    import re, unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:30]


def build(cfg, run, catch_up):
    plan, src = [], cfg["sources"]
    s = cfg["search"]
    if "linkedin" in run["sources"] and src.get("linkedin", {}).get("enabled"):
        li = src["linkedin"]
        for i, srch in enumerate(li["searches"], 1):
            inp = {"titles": s["titles"], "locations": srch["locations"],
                   "publishedAt": "r604800" if catch_up else li.get("published_at", "r86400"),
                   "under10Applicants": li.get("under_10_applicants", True),
                   "contractTypes": s.get("contract_types", ["F", "C"]),
                   "experienceLevels": s.get("experience_levels", ["3", "4", "5"]),
                   "rows": li.get("rows_per_title_location", 15),
                   "companyProfile": False, "enrichCompany": False}
            if srch.get("work_types"):
                inp["workTypes"] = srch["work_types"]
            if srch.get("titles"):
                inp["titles"] = srch["titles"]
            plan.append({"key": f"li_{i}_{slugify(srch['name'])}", "source": "linkedin", "actor": LINKEDIN_ACTOR,
                         "input": inp, "timeout": 900, "max_usd": li.get("max_usd_per_run", 1)})
    if "hiring_cafe" in run["sources"] and src.get("hiring_cafe", {}).get("enabled"):
        hc = src["hiring_cafe"]
        user = slugify(cfg["profile"]["name"].split()[0])
        for loc in hc["locations"]:
            for kw in hc["keywords"]:
                inp = {"keyword": kw, "location": loc["label"], "dateFetchedPastNDays": hc.get("days_back", 7),
                       "sortBy": "date", "maxItems": loc.get("max_items", 40), "enrichDescription": True,
                       "incrementalMode": True, "skipUnchanged": True,
                       "watchStateKey": f"jsa-{user}-{slugify(kw)}-{slugify(loc['label'])}"}
                if loc.get("remote_only"):
                    inp["workplaceType"] = "Remote"
                plan.append({"key": f"hc_{slugify(kw)}_{slugify(loc['label'])}", "source": "hiring_cafe",
                             "actor": HIRING_CAFE_ACTOR, "input": inp, "timeout": 600,
                             "max_usd": hc.get("max_usd_per_run", 0.3)})
    return plan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="auto")
    ap.add_argument("--catch-up", action="store_true")
    ap.add_argument("--out", default=os.path.expanduser("~/jsa-tmp/plan.json"))
    ap.add_argument("--config")
    a = ap.parse_args()
    cfg = load_config(a.config)
    if not cfg.get("apify", {}).get("enabled"):
        print("Apify disabled in config: no Apify plan. Run Indeed (connector) only.")
        write_json(a.out, []); return
    run = pick_run(cfg, a.mode)
    plan = build(cfg, run, a.catch_up)
    write_json(a.out, plan)
    est = sum(EST_USD.get(p["source"], 0.03) for p in plan)
    cap = sum(p["max_usd"] for p in plan)
    print(f"run: {run['name']} · {len(plan)} Apify runs · est. ~${est:.2f} (hard cap ${cap:.2f})"
          + (" · catch-up 7-day LinkedIn window" if a.catch_up else ""))
    print(f"indeed (connector): {'yes' if 'indeed' in run['sources'] and cfg['sources'].get('indeed', {}).get('enabled') else 'no'}")
    print(f"plan -> {a.out}")


if __name__ == "__main__":
    main()
