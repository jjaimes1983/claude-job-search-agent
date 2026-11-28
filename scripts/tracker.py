#!/usr/bin/env python3
"""Local tracker: one JSON object per line in tracker/roles.jsonl (path from config).

Usage:
  tracker.py seen <company> <title> [job_id]     prints SEEN <row id> or NEW
  tracker.py upsert <row.json>                   insert or merge one row (or a list of rows)
  tracker.py list [status]                       one line per row
  tracker.py import-csv <file.csv>               bulk import (columns = field names)

Row fields: id (slug of company + title), company, role, job_ids (list), reviewed,
score, ten_sec, tier, verdict, status (evaluated, skipped, cv_ready, applied,
rejected, closed, in_process, no_response), channel, url, notes, next, updated.
Status set by hand (applied, rejected, closed, in_process, no_response) is never
overwritten by a run.
"""
import csv, datetime, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jsa_common import home, load_config, norm, read_json, slug  # noqa: E402

MANUAL = {"applied", "rejected", "closed", "in_process", "no_response"}


def path():
    try:
        rel = (load_config().get("tracker") or {}).get("path", "tracker/roles.jsonl")
    except SystemExit:
        rel = "tracker/roles.jsonl"
    return os.path.join(home(), rel)


def load():
    p = path()
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def save(rows):
    p = path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, p)


def find(rows, company, title, job_id=None):
    ck, tk = norm(company), norm(title)
    for r in rows:
        if job_id and job_id in (r.get("job_ids") or []):
            return r
        rc = norm(r.get("company", ""))
        if (ck and rc and (ck in rc or rc in ck)) and norm(r.get("role", "")) == tk:
            return r
    return None


def upsert(rows, new):
    new = dict(new)
    new.setdefault("id", slug(new.get("company", ""), new.get("role", "")))
    new["updated"] = datetime.date.today().isoformat()
    old = next((r for r in rows if r["id"] == new["id"]), None) or \
        find(rows, new.get("company", ""), new.get("role", ""), (new.get("job_ids") or [None])[0])
    if not old:
        rows.append(new); return "inserted", new["id"]
    if old.get("status") in MANUAL:
        new.pop("status", None)
    ids = list(dict.fromkeys((old.get("job_ids") or []) + (new.pop("job_ids", None) or [])))
    old.update(new); old["job_ids"] = ids
    return "updated", old["id"]


def main(a):
    cmd = a[1] if len(a) > 1 else ""
    rows = load()
    if cmd == "seen":
        r = find(rows, a[2], a[3], a[4] if len(a) > 4 else None)
        print(f"SEEN {r['id']} ({r.get('status')}, {r.get('score')})" if r else "NEW")
    elif cmd == "upsert":
        data = read_json(a[2]) if a[2] != "-" else json.load(sys.stdin)
        for row in (data if isinstance(data, list) else [data]):
            print(*upsert(rows, row))
        save(rows)
    elif cmd == "list":
        for r in rows:
            if len(a) < 3 or r.get("status") == a[2]:
                print(f"{r.get('reviewed','')} | {r.get('status','')} | {r.get('score','')} | {r.get('company','')} - {r.get('role','')}")
        print(f"{len(rows)} rows")
    elif cmd == "import-csv":
        with open(a[2], encoding="utf-8") as f:
            for row in csv.DictReader(f):
                upsert(rows, {k: v for k, v in row.items() if v})
        save(rows); print(f"{len(rows)} rows")
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
