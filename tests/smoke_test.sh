#!/usr/bin/env bash
# Offline smoke test with fictional fixtures. Usage: bash tests/smoke_test.sh
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
export JSA_HOME="$(mktemp -d)"
cp "$REPO/config/config.example.yaml" "$JSA_HOME/config.yaml"
S="$REPO/scripts"
echo '{"company":"Northwind","role":"Product Owner","status":"applied","score":72}' > "$JSA_HOME/row.json"
python3 "$S/tracker.py" upsert "$JSA_HOME/row.json"
python3 "$S/plan_run.py" --mode morning --out "$JSA_HOME/plan.json"
python3 "$S/plan_run.py" --mode midday --catch-up --out "$JSA_HOME/plan2.json"
python3 "$S/normalize.py" build "$REPO/tests/fixtures/raw" "$JSA_HOME/cands.json"
python3 "$S/normalize.py" show "$JSA_HOME/cands.json" 0 200
python3 "$S/tracker.py" seen "Northwind Ltd" "Product Owner"
echo '{"company":"Northwind","role":"Product Owner","status":"skipped","score":40}' > "$JSA_HOME/row2.json"
python3 "$S/tracker.py" upsert "$JSA_HOME/row2.json"
python3 "$S/tracker.py" list
python3 "$S/check_setup.py" --no-network || true
echo "SMOKE OK"
