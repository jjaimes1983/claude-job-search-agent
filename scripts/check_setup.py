#!/usr/bin/env python3
"""Check a job-search folder is ready to run, and estimate the monthly Apify cost.

Usage: check_setup.py [--no-network]

Checks: config.yaml loads and has the required sections; the fact bank is named;
at least one source is on; the CV and tracker folders can be created; secrets/ is
not inside a git repo without a .gitignore rule; the Apify token works (unless
--no-network). Prints PASS/WARN/FAIL lines and exits 1 on any FAIL.
"""
import os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jsa_common import home, load_config  # noqa: E402
import plan_run  # noqa: E402

results = []


def report(level, msg):
    results.append(level); print(f"{level}: {msg}")


def main():
    net = "--no-network" not in sys.argv
    h = home()
    cfg = load_config()
    for sec in ("profile", "search", "geography", "sources", "schedule", "output"):
        report("PASS" if sec in cfg else "FAIL", f"config section '{sec}'")
    langs = cfg.get("profile", {}).get("languages") or []
    report("PASS" if langs else "FAIL", f"languages listed: {', '.join(l['language'] for l in langs) or 'none'}")
    fb = (cfg.get("context") or {}).get("fact_bank_doc")
    report("PASS" if fb else "FAIL", f"fact bank doc: {fb or 'not set (run the setup skill fact-bank step)'}")
    on = [k for k, v in cfg.get("sources", {}).items() if v.get("enabled")]
    report("PASS" if on else "FAIL", f"sources on: {', '.join(on) or 'none'}")
    needs_apify = [k for k in on if k in ("linkedin", "hiring_cafe")]
    apify_on = (cfg.get("apify") or {}).get("enabled")
    if needs_apify and not apify_on:
        report("FAIL", f"{', '.join(needs_apify)} need Apify, but apify.enabled is false")
    for key in ("cv_folder",):
        p = os.path.join(h, cfg["output"].get(key, "CVs"))
        os.makedirs(p, exist_ok=True); report("PASS", f"CV folder {p}")
    tp = os.path.join(h, (cfg.get("tracker") or {}).get("path", "tracker/roles.jsonl"))
    os.makedirs(os.path.dirname(tp), exist_ok=True); report("PASS", f"tracker {tp}")

    # secrets must never be committed
    try:
        top = subprocess.run(["git", "-C", h, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if top.returncode == 0:
            ign = subprocess.run(["git", "-C", h, "check-ignore", "-q", "secrets/x", "config.yaml"], capture_output=True)
            report("PASS" if ign.returncode == 0 else "FAIL",
                   "secrets/ and config.yaml are git-ignored" if ign.returncode == 0
                   else "this folder is a git repo and secrets/ or config.yaml is NOT ignored")
    except FileNotFoundError:
        pass

    if apify_on:
        import apify_rest
        if net and cfg["apify"].get("mode", "auto") in ("rest", "auto"):
            try:
                msg = apify_rest.ping()
                report("WARN" if "NOT ALLOWED" in msg else "PASS", f"Apify REST: {msg}")
            except SystemExit as e:
                report("FAIL" if cfg["apify"]["mode"] == "rest" else "WARN", f"Apify REST: {e}")
        # cost estimate
        per_month = 0.0
        for run in cfg["schedule"]["runs"]:
            plan = plan_run.build(cfg, run, False)
            days = run.get("days", "1-5")
            per_week = 5 if days == "1-5" else 7 if days in ("*", "0-6", "1-7") else len(str(days).split(","))
            per_month += sum(plan_run.EST_USD.get(p["source"], 0.03) for p in plan) * per_week * 4.33
        budget = cfg["apify"].get("monthly_budget_usd", 0)
        lvl = "PASS" if not budget or per_month <= budget else "WARN"
        report(lvl, f"estimated Apify cost ~${per_month:.0f}/month (budget ${budget}); free plan covers ~$5")
    sys.exit(1 if "FAIL" in results else 0)


if __name__ == "__main__":
    main()
