"""Nightly review: read every decision, fill and miss; measure calibration; propose changes.

What this module may do on its own:
  * write a report and a brain brief,
  * write a candidate calibration map (which, by construction in policy.Calibration, can
    only LOWER the win probability used for sizing relative to the model's own number).
What it may not do: touch HardLimits, loosen a gate, or promote schema wording. Schema text
rewrites are drafted by the brain from the brief and ship through the gated pipeline in
docs/agenkit/BUILD_PLAN.md (validate -> tests -> shadow replay -> operator approval).
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

HORIZON_BARS = 15
BUCKET_EDGES = (0.0, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0001)


def load(path: str | Path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]


def brier(pairs: list[tuple[float, int]]) -> float | None:
    """Mean squared error between forecast probability and 0/1 outcome. 0.25 = coin flip."""
    return sum((p - o) ** 2 for p, o in pairs) / len(pairs) if pairs else None


def resolve(records: list[dict], horizon: int = HORIZON_BARS, max_hold: int = 240) -> list[dict]:
    """Attach forward outcomes to each directional decision using LATER journal rows only.

    Two outcomes, both shadow outcomes that exist for decisions that did not trade too:
      dir_hit  the mid moved in the judged direction by more than the spread after
               ``horizon`` bars. This is the event the direction question asks about and
               is what the Brier score is measured against.
      win      the take-profit level was touched before the stop level (None while
               neither has been touched and fewer than ``max_hold`` bars have passed;
               a time-out counts as a loss). This is the event Kelly sizing needs.
    """
    by_sym = defaultdict(list)
    for r in records:
        if r.get("kind") == "decision" and "snapshot" in r:
            by_sym[r["symbol"]].append(r)
    out = []
    for sym, rows in by_sym.items():
        rows.sort(key=lambda r: r["ts"])
        for i, r in enumerate(rows):
            j, d = r.get("judgement"), r.get("decision") or {}
            if not j or j["direction"] == "neutral" or i + horizon >= len(rows):
                continue
            m0 = r["snapshot"]["mid"]
            sgn = 1 if j["direction"] == "long" else -1
            move = lambda x: (x["snapshot"]["mid"] / m0 - 1) * 1e4 * sgn
            fwd = move(rows[i + horizon])
            win = None
            if d.get("stop_bps"):
                for k, x in enumerate(rows[i + 1:i + 1 + max_hold]):
                    if move(x) <= -d["stop_bps"]:
                        win = 0
                        break
                    if move(x) >= d["take_bps"]:
                        win = 1
                        break
                else:
                    if len(rows) - i - 1 >= max_hold:
                        win = 0
            path = [move(x) for x in rows[i + 1:i + 4]]
            spread = r["snapshot"].get("spr_bps") or 0.0
            out.append({"ts": r["ts"], "symbol": sym, "p": j["direction_prob"], "conf": j["direction_conf"],
                        "toxic": j["toxic_flow"], "quality": j["setup_quality"], "action": r["action"],
                        "blocked_by": r.get("blocked_by", []), "fwd_bps": fwd, "dir_hit": int(fwd > spread),
                        "win": win, "adverse": int(min(path) < -2 * spread) if path else 0,
                        "schema_version": r.get("schema_version")})
    return out


def calibration_buckets(resolved: list[dict]) -> list[list]:
    out = []
    for lo, hi in zip(BUCKET_EDGES, BUCKET_EDGES[1:]):
        rows = [r for r in resolved if lo <= r["p"] < hi and r["win"] is not None]
        if rows:
            out.append([lo, min(hi, 1.0), sum(r["win"] for r in rows) / len(rows), len(rows)])
    return out


def run(journal_path: str | Path, out_dir: str | Path) -> dict:
    records = load(journal_path)
    resolved = resolve(records)
    decisions = [r for r in records if r.get("kind") == "decision"]
    exits = [r for r in records if r.get("kind") == "exit" and r.get("fill")]
    entries = [r for r in decisions if r.get("fill")]
    misses = [r for r in resolved if r["action"] != "enter" and r["win"]]
    false_fires = [r for r in resolved if r["action"] == "enter" and r["win"] == 0]
    blocked = defaultdict(lambda: [0, 0])
    for r in resolved:
        for g in r["blocked_by"]:
            blocked[g][0] += 1
            blocked[g][1] += r["win"] or 0
    equities = [r["equity"] for r in records if "equity" in r]
    summary = {
        "decisions": len(decisions), "entries": len(entries), "exits": len(exits),
        "resolved": len(resolved), "misses": len(misses), "false_fires": len(false_fires),
        "brier_direction": brier([(r["p"], r["dir_hit"]) for r in resolved]),
        "brier_toxic_flow": brier([(r["toxic"], r["adverse"]) for r in resolved]),
        "base_rate_dir_hit": sum(r["dir_hit"] for r in resolved) / len(resolved) if resolved else None,
        "barrier_resolved": sum(1 for r in resolved if r["win"] is not None),
        "barrier_win_rate": (lambda w: sum(w) / len(w) if w else None)([r["win"] for r in resolved if r["win"] is not None]),
        "calibration_buckets": calibration_buckets(resolved),
        "gate_blocks": {g: {"blocked": n, "would_have_won": w} for g, (n, w) in sorted(blocked.items())},
        "equity_start": equities[0] if equities else None,
        "equity_end": equities[-1] if equities else None,
        "fees_paid": sum(r["fill"]["fee"] for r in entries + exits),
        "jev_errors": sum(1 for r in decisions if "jev_error" in r.get("blocked_by", [])),
        "escalations": sum(1 for r in decisions if r.get("action") == "escalate"),
        "max_snapshot_tokens_est": max((r.get("snapshot_tokens_est", 0) for r in decisions), default=0),
        "horizon_bars": HORIZON_BARS,
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    (out / "calibration.candidate.json").write_text(json.dumps(
        {"buckets": summary["calibration_buckets"], "min_samples": 30}, indent=2))
    (out / "brain_brief.md").write_text(_brief(summary, misses, false_fires))
    return summary


def _brief(s: dict, misses: list[dict], false_fires: list[dict]) -> str:
    def rows(xs):
        return "\n".join(f"- {r['symbol']} ts={r['ts']} p={r['p']:.2f} conf={r['conf']:.2f} "
                         f"quality={r['quality']:.2f} fwd={r['fwd_bps']:.0f}bps blocked_by={r['blocked_by']}"
                         for r in xs[:40]) or "- none"
    return f"""# Nightly brief for the brain

Summary (shadow outcomes; direction horizon {s['horizon_bars']} bars):

```json
{json.dumps(s, indent=2)}
```

A Brier score of 0.25 is a coin flip; lower is better. Compare `brier_direction` against the
base rate before concluding anything, and treat fewer than 200 resolved decisions as noise.

## Misses (did not trade, take-profit would have been reached before the stop)
{rows(misses)}

## False fires (traded, stop reached first or timed out)
{rows(false_fires)}

## Your task
Propose wording changes to the Jev schemas in `schemas/jev/` that would make each question
more atomic and better calibrated, as `schemas/jev/candidates/<SYMBOL>.json` with `version`
incremented. Keep the five question ids, types and option lists unchanged. Do not add
numbers that gate or size trades; the validator rejects them. Then run `scripts/nightly.sh
gate` and stop for operator approval.
"""
