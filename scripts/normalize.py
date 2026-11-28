#!/usr/bin/env python3
"""Turn raw Apify datasets into one deduplicated candidate list, and print one JD at a time.

Usage:
  normalize.py build <raw_dir> <candidates.json>   raw_dir holds li_*.json / hc_*.json from fetch-all
  normalize.py add-indeed <candidates.json> <indeed.json>   merge Indeed rows (list of
        {id,title,company,location,posted,url,description}) gathered through the connector
  normalize.py show <candidates.json> <n> [maxChars=6000]   print candidate n's JD as plain text

The mechanical filters live here (dedupe, title keywords, recency, stated language
requirements, tracker). Judgement calls stay with Claude: geography tier (especially
remote restrictions), the language a JD is really written in, and scoring.
Each candidate gets a tier_hint from config geography; "check" means Claude decides.
"""
import collections, datetime, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jsa_common import get_path, load_config, norm, read_json, write_json  # noqa: E402
import tracker  # noqa: E402

# A title must match one of these (case-insensitive) to be kept. Override with
# search.include_title_patterns in config. Plain "product" was too loose: it kept
# Production Planner, Product Controller, Product Architect, Product Brand Manager.
DEFAULT_TITLE_PATTERNS = [
    r"product\s*(manager|owner|lead|management|director)", r"head of product", r"platform owner",
    r"\b(t?pm|po)\b", r"produktmanager|produkt\s*owner|produkteier|produktleder|produktchef",
    r"propietario de producto|responsable de producto|chef de produit|chef de projet produit",
]


def from_linkedin(r):
    return {"source": "LinkedIn (Apify)", "id": str(r.get("id")), "title": r.get("title"),
            "company": r.get("companyName"), "location": r.get("location"), "work_type": r.get("workType"),
            "posted": r.get("postedTime"), "url": r.get("jobUrl"), "apply_url": r.get("applyUrl") or r.get("jobUrl"),
            "languages": [], "description": r.get("description") or ""}


def from_hiring_cafe(r):
    v = r.get("v5_processed_job_data") or {}
    return {"source": "hiring.cafe (Apify)", "id": r.get("id"), "title": get_path(r, "job_information.title"),
            "company": v.get("company_name"), "location": v.get("formatted_workplace_location"),
            "work_type": v.get("workplace_type"), "posted": (v.get("estimated_publish_date") or "")[:10],
            "url": r.get("apply_url"), "apply_url": r.get("apply_url"),
            "languages": v.get("language_requirements") or [], "countries": v.get("workplace_countries") or [],
            "hc_applies": get_path(r, "job_information.num_applies"),
            "description": get_path(r, "job_information.description") or ""}


def outside_tiers(cfg, c):
    """True when the posting names specific cities (or a list of them), none in any tier, and it isn't remote.
    Bare countries/regions ("Spain", "Norway", "European Union") stay in: LinkedIn uses them for remote roles."""
    loc, wt = (c.get("location") or ""), (c.get("work_type") or "").lower()
    if wt == "remote" or "remote" in (c.get("title") or "").lower():
        return False
    parts = [p.strip() for p in re.split(r"\bor\b", loc) if p.strip()]
    if not parts or not any("," in p for p in parts):
        return False
    cities = [x.lower() for t in cfg["geography"]["tiers"] for x in t.get("onsite_hybrid", [])]
    return not any(city in loc.lower() for city in cities)


def tier_hint(cfg, c):
    loc, wt = (c.get("location") or "").lower(), (c.get("work_type") or "").lower()
    for t in cfg["geography"]["tiers"]:
        if wt == "remote" or "remote" in (c.get("title") or "").lower():
            if t.get("remote_open_to"):
                return f"{t['name']} (remote?) check"
        for city in t.get("onsite_hybrid", []):
            if city.lower() in loc:
                return t["name"]
    return "check"


def build(raw_dir, out):
    cfg = load_config()
    s = cfg["search"]
    excl = [k.lower() for k in s.get("exclude_title_keywords", [])]
    pats = [re.compile(p, re.I) for p in s.get("include_title_patterns") or DEFAULT_TITLE_PATTERNS]
    spoken = {l["language"].lower() for l in cfg["profile"]["languages"]}
    days = cfg["sources"].get("hiring_cafe", {}).get("days_back", 7)
    cutoff = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
    rows = tracker.load()
    keep, seen_ids, seen_ct = [], set(), {}
    skipped = collections.Counter()
    already = []
    counts = collections.Counter()
    for fn in sorted(os.listdir(raw_dir)):
        if not fn.endswith(".json"):
            continue
        conv = from_linkedin if fn.startswith("li_") else from_hiring_cafe if fn.startswith("hc_") else None
        if not conv:
            continue
        data = read_json(os.path.join(raw_dir, fn))
        counts[fn[:-5]] = len(data)
        for r in data:
            c = conv(r); c["raw_key"] = fn[:-5]
            t = (c["title"] or "").lower()
            if c["id"] in seen_ids:
                skipped["duplicate id"] += 1; continue
            seen_ids.add(c["id"])
            if not any(p.search(t) for p in pats) or any(k in t for k in excl):
                skipped["title"] += 1; continue
            if outside_tiers(cfg, c):
                skipped["geography (cities outside every tier)"] += 1; continue
            if c["source"].startswith("hiring") and c["posted"] and c["posted"] < cutoff:
                skipped[f"older than {days} days"] += 1; continue
            if c["languages"] and any(l.lower() not in spoken for l in c["languages"]):
                skipped["language (stated requirement)"] += 1; continue
            ct = (norm(c["company"]), norm(c["title"]))
            if ct in seen_ct:
                seen_ct[ct].setdefault("also", []).append(f"{c['source']} {c['location']}")
                skipped["duplicate company+title"] += 1; continue
            hit = tracker.find(rows, c["company"] or "", c["title"] or "", c["id"])
            if hit:
                already.append(f"{c['company']} - {c['title']} ({hit.get('status')}, {hit.get('score')})")
                skipped["already in tracker"] += 1; continue
            c["tier_hint"] = tier_hint(cfg, c)
            seen_ct[ct] = c
            keep.append(c)
    for i, c in enumerate(keep):
        c["n"] = i
    write_json(out, keep)
    print("raw rows per dataset: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    print(f"kept {len(keep)} · skipped: " + ", ".join(f"{k} {v}" for k, v in skipped.items()))
    if already:
        print("already seen: " + "; ".join(already[:40]))
    for c in keep:
        print(f"[{c['n']}] {c['title']} | {c['company']} | {c['location']} | {c['work_type']} | {c['posted']} | "
              f"{c['source']} | tier {c['tier_hint']}" + (f" | also {c['also']}" if c.get("also") else ""))


def add_indeed(cands_path, indeed_path):
    cands = read_json(cands_path)
    have = {(norm(c["company"]), norm(c["title"])) for c in cands}
    added = 0
    for r in read_json(indeed_path):
        key = (norm(r.get("company")), norm(r.get("title")))
        if key in have:
            continue
        r = dict(r, source="Indeed", n=len(cands), languages=[], tier_hint="check")
        cands.append(r); have.add(key); added += 1
    write_json(cands_path, cands)
    print(f"added {added} Indeed rows")


def show(cands_path, n, max_chars=6000):
    c = read_json(cands_path)[int(n)]
    t = re.sub(r"<[^>]+>", " ", html.unescape(c.get("description") or ""))
    t = re.sub(r"\s+", " ", t).strip()
    meta = {k: c.get(k) for k in ("title", "company", "location", "work_type", "posted", "source", "id",
                                  "apply_url", "countries", "hc_applies", "also")}
    print(json.dumps(meta, ensure_ascii=False))
    print(t[:int(max_chars)] or "(no description in dataset: open apply_url or mark 'JD not retrievable')")


if __name__ == "__main__":
    a = sys.argv
    if len(a) > 3 and a[1] == "build":
        build(a[2], a[3])
    elif len(a) > 3 and a[1] == "add-indeed":
        add_indeed(a[2], a[3])
    elif len(a) > 3 and a[1] == "show":
        show(a[2], a[3], a[4] if len(a) > 4 else 6000)
    else:
        print(__doc__)
