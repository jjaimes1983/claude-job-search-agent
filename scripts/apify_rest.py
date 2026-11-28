#!/usr/bin/env python3
"""Apify REST client for the job-search agent. Used when the Apify connector in Claude
is unavailable, or always when config apify.mode is "rest".

Token: $APIFY_TOKEN, else the file named in config apify.token_file (default
secrets/apify_token, also .txt/.rtf). The token is never printed.

Usage:
  apify_rest.py ping                                   check the token works
  apify_rest.py start <user/actor> <input.json> [timeoutSecs=900] [maxUsd=1]
  apify_rest.py start-plan <plan.json> <runs.json>     start every run in a plan (see plan_run.py)
  apify_rest.py status <runId>
  apify_rest.py wait <runId> [maxSecs=150]             poll until terminal or maxSecs
  apify_rest.py wait-all <runs.json> [maxSecs=150]     poll all runs; updates runs.json
  apify_rest.py items <datasetId> [fields] [offset=0] [limit=1000] [outfile]
        fields may use dotted paths (job_information.title); they are projected
        client-side because the API's fields filter only works on top-level keys.
  apify_rest.py fetch-all <runs.json> <outdir>         save every finished run's items to <outdir>/<key>.json
  apify_rest.py usage                                  this month's Apify usage in USD
"""
import json, os, re, sys, time, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jsa_common import get_path, home, read_json, write_json  # noqa: E402

BASE = "https://api.apify.com/v2"
TERMINAL = {"SUCCEEDED", "FAILED", "ABORTED", "TIMED-OUT"}


def token():
    t = os.environ.get("APIFY_TOKEN")
    if t:
        return t.strip()
    rel = "secrets/apify_token"
    try:
        from jsa_common import load_config
        cfg_path = os.path.join(home(), "config.yaml")
        if os.path.exists(cfg_path):
            rel = (load_config(cfg_path).get("apify") or {}).get("token_file") or rel
    except SystemExit:
        pass
    base = os.path.join(home(), rel)
    for p in (base, base + ".txt", base + ".rtf", os.path.splitext(base)[0] + ".rtf"):
        if os.path.exists(p):
            m = re.search(r"apify_api_[A-Za-z0-9]+", open(p, encoding="utf-8", errors="ignore").read())
            if m:
                return m.group(0)
    sys.exit(f"ERROR: no Apify token. Set APIFY_TOKEN or put it in {base} (see docs/apify-setup.md).")


class ApifyError(Exception):
    def __init__(self, code, msg):
        super().__init__(msg); self.code = code


def call(method, path, body=None, soft=False):
    """soft=True raises ApifyError instead of exiting, so callers can try another endpoint."""
    req = urllib.request.Request(
        BASE + path, method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + token(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        msg = e.read()[:300].decode(errors="ignore")
        hint = {401: " (token wrong or revoked)", 403: " (token lacks permission for this call)",
                402: " (usage limit reached: check Apify billing)"}.get(e.code, "")
        if soft:
            raise ApifyError(e.code, msg)
        sys.exit(f"ERROR HTTP {e.code}{hint}: {msg}")
    except urllib.error.URLError as e:
        sys.exit(f"ERROR network: {e.reason} (is api.apify.com allowed on this machine?)")


def ping():
    """Works with full and scoped tokens: scoped tokens can't read /users/me but can read the Actors."""
    try:
        me = call("GET", "/users/me", soft=True)["data"]
        return f"OK token works; Apify user {me.get('username')}, plan {(me.get('plan') or {}).get('id', '?')}"
    except ApifyError as e:
        if e.code != 403:
            sys.exit(f"ERROR HTTP {e.code}: {e}")
    ok = []
    for actor in ("bebity~linkedin-jobs-scraper", "memo23~apify-hiring-cafe-scraper"):
        try:
            call("GET", f"/acts/{actor}", soft=True); ok.append(actor.replace("~", "/"))
        except ApifyError as e:
            ok.append(f"{actor.replace('~', '/')} NOT ALLOWED ({e.code})")
    return "OK scoped token; Actors: " + ", ".join(ok)


def run_info(d):
    d = d["data"]
    return {"runId": d["id"], "status": d["status"], "datasetId": d.get("defaultDatasetId"),
            "runTimeSecs": (d.get("stats") or {}).get("runTimeSecs"), "usageUsd": d.get("usageTotalUsd")}


def start(actor, inp, timeout=900, max_usd=1):
    actor = actor.replace("/", "~")
    return run_info(call("POST", f"/acts/{actor}/runs?timeout={timeout}&maxTotalChargeUsd={max_usd}", inp))


def project(rows, fields):
    if not fields:
        return rows
    fl = [f for f in fields.split(",") if f]
    return [{f: get_path(r, f) for f in fl} for r in rows]


def items(ds, fields="", off=0, lim=1000):
    top = sorted({f.split(".")[0] for f in fields.split(",") if f}) if fields else []
    q = f"/datasets/{ds}/items?clean=1&format=json&offset={off}&limit={lim}"
    if top:
        q += "&fields=" + ",".join(top)
    return project(call("GET", q), fields)


def main(a):
    cmd = a[1] if len(a) > 1 else ""
    if cmd == "ping":
        print(ping())
    elif cmd == "start":
        print(json.dumps(start(a[2], json.load(open(a[3])), a[4] if len(a) > 4 else 900, a[5] if len(a) > 5 else 1)))
    elif cmd == "start-plan":
        plan, runs = read_json(a[2]), []
        for p in plan:
            info = start(p["actor"], p["input"], p.get("timeout", 900), p.get("max_usd", 1))
            info.update(key=p["key"], source=p["source"], started=time.time())
            runs.append(info)
            print(json.dumps({k: info[k] for k in ("key", "runId", "status")}))
        write_json(a[3], runs)
    elif cmd == "status":
        print(json.dumps(run_info(call("GET", f"/actor-runs/{a[2]}"))))
    elif cmd == "wait":
        end = time.time() + int(a[3] if len(a) > 3 else 150)
        while True:
            i = run_info(call("GET", f"/actor-runs/{a[2]}"))
            if i["status"] in TERMINAL or time.time() > end:
                print(json.dumps(i)); break
            time.sleep(10)
    elif cmd == "wait-all":
        runs, end = read_json(a[2]), time.time() + int(a[3] if len(a) > 3 else 150)
        while True:
            for r in runs:
                if r["status"] not in TERMINAL:
                    r.update(run_info(call("GET", f"/actor-runs/{r['runId']}")))
            pending = [r["key"] for r in runs if r["status"] not in TERMINAL]
            if not pending or time.time() > end:
                break
            time.sleep(10)
        write_json(a[2], runs)
        for r in runs:
            print(f"{r['key']}: {r['status']} {r.get('runTimeSecs')}s ${r.get('usageUsd') or 0:.3f}")
        print("PENDING: " + ",".join(pending) if pending else "ALL TERMINAL")
    elif cmd == "items":
        data = items(a[2], a[3] if len(a) > 3 else "", a[4] if len(a) > 4 else 0, a[5] if len(a) > 5 else 1000)
        if len(a) > 6:
            write_json(a[6], data); print(f"{len(data)} items -> {a[6]}")
        else:
            print(json.dumps(data, ensure_ascii=False))
    elif cmd == "fetch-all":
        os.makedirs(a[3], exist_ok=True)
        for r in read_json(a[2]):
            if r["status"] in ("SUCCEEDED", "TIMED-OUT", "ABORTED"):  # partial results are still useful
                data = items(r["datasetId"])
                write_json(os.path.join(a[3], r["key"] + ".json"), data)
                print(f"{r['key']}: {len(data)} items ({r['status']})")
            else:
                print(f"{r['key']}: skipped ({r['status']})")
    elif cmd == "usage":
        try:
            d = call("GET", "/users/me/usage/monthly", soft=True)["data"]
        except ApifyError as e:
            sys.exit(f"usage not readable with this token (HTTP {e.code}; scoped tokens can't): check Apify Console > Billing")
        print(json.dumps({"usageUsd": round(d.get("totalUsageCreditsUsdAfterVolumeDiscount", 0) or 0, 2),
                          "cycle": d.get("usageCycle")}))
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
