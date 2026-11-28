"""Shared helpers for the job-search agent scripts. Standard library only, plus PyYAML for config."""
import json, os, re, sys, unicodedata

ROOT_ENV = "JSA_HOME"  # optional: the job-search folder (holds config.yaml, secrets/, tracker/)


def home():
    """The job-search folder: $JSA_HOME, else the parent of scripts/."""
    return os.path.abspath(os.environ.get(ROOT_ENV) or os.path.join(os.path.dirname(__file__), ".."))


def load_config(path=None):
    path = path or os.path.join(home(), "config.yaml")
    if not os.path.exists(path):
        sys.exit(f"ERROR: no config at {path}. Run the job-search-setup skill or copy config/config.example.yaml.")
    try:
        import yaml
    except ImportError:
        sys.exit("ERROR: PyYAML missing. Install it with: python3 -m pip install --user pyyaml")
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_path(obj, dotted):
    """Read a dotted path such as 'v5_processed_job_data.company_name' from nested dicts."""
    cur = obj
    for part in dotted.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(part)
    return cur


def norm(text):
    """Loose key for company/title matching: lowercase, no accents, no punctuation, no legal suffixes."""
    t = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().lower()
    # Drop gender markers like (m/f/d); keep other parentheses: "Senior PM (Enterprise)" and
    # "Senior PM (Licensing & Billing)" are different roles.
    t = re.sub(r"\((?:[mwfdxh]\s*/\s*)+[mwfdxh]\)|\(all genders\)", " ", t)
    t = re.sub(r"(?<=\b[a-z])\.(?=[a-z]\b)", "", t).replace(".", " ")  # S.L. -> sl
    t = re.sub(r"[^a-z0-9]+", " ", t)
    t = re.sub(r"\b(sl|sa|ag|gmbh|bv|ltd|limited|inc|plc|as|ab|group|the|m f d|m w d|f m d|all genders)\b", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def slug(company, title):
    s = f"{company} {title}"
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:120]


def read_json(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict) and "items" in data:
        data = data["items"]
    return data


def write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
