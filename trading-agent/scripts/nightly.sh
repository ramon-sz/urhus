#!/usr/bin/env bash
# Overnight loop. `review` measures the session; `gate` checks candidate schemas.
# Neither step changes a live schema, a gate threshold or a hard limit.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-.venv/bin/python}"
DAY="$(date -u +%F)"
OUT="runtime/review/$DAY"

case "${1:-review}" in
  review)
    PYTHONPATH=src "$PY" -m urhus_agent.cli review --journal runtime/journal.jsonl --out "$OUT"
    echo "Brain brief: $OUT/brain_brief.md"
    echo "Next: the brain drafts schemas/jev/candidates/<SYM>.json, then run: $0 gate"
    ;;
  gate)
    shopt -s nullglob
    cands=(schemas/jev/candidates/*.json)
    if [ ${#cands[@]} -eq 0 ]; then echo "no candidate schemas"; exit 0; fi
    PYTHONPATH=src "$PY" - "${cands[@]}" <<'PYEOF'
import sys
from pathlib import Path
from urhus_agent.jev import load_schema
for p in sys.argv[1:]:
    cand = load_schema(p)
    live = load_schema(Path("schemas/jev") / Path(p).name)
    assert cand.symbol == live.symbol, f"{p}: symbol changed"
    assert cand.version == live.version + 1, f"{p}: version must be live+1"
    assert cand.allowed_sides == live.allowed_sides, f"{p}: allowed_sides is a research decision, not a nightly one"
    print("candidate ok:", p)
PYEOF
    "$PY" -m pytest -q
    echo "GATE: candidates are valid and tests pass. Promotion needs operator approval:"
    echo "  git mv schemas/jev/candidates/<SYM>.json schemas/jev/<SYM>.json && git commit"
    ;;
  *) echo "usage: $0 [review|gate]"; exit 2 ;;
esac
