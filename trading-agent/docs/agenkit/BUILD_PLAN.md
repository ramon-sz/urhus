# Build plan — six phases, one approval gate each

**AgenKit status.** AgenKit (agenkit.xyz) is a paid CLI that needs a licence key
(`npx agenkit activate <key>` then `npx agenkit install engineering-kit`). No key was available
in this build, so it was **not installed**. This plan follows the same six phases AgenKit's
`/agenkit` pipeline runs (orient, spec, architecture, test-first build, review, ship), with the
artefacts at fixed paths so `/agenkit` can pick the project up once a key is activated. Phases
1–5 were executed for v0.1; phase 6 is open and is the operator's.

| # | Phase | Artefacts (paths relative to `trading-agent/`) | Gate — operator approves | Status |
|---|---|---|---|---|
| 1 | Orient | `research/2026-11-12-market-research.md` | Regime call and the eight finalists | done, awaiting approval |
| 2 | Spec | `README.md` (contract), `schemas/jev/*.json`, `scripts/compile_schemas.py` | Schema wording; allowed side per symbol | done, awaiting approval |
| 3 | Architecture | `README.md` §Architecture; module boundaries below | Brain/reflex split; what code owns | done |
| 4 | Build, test-first | `src/urhus_agent/*.py`, `tests/*.py` | `pytest` green | done: 45 tests pass |
| 5 | Review | `README.md` §Known limits; "What could I be wrong about" in the hand-off | Findings accepted or fixed | done once; repeat nightly |
| 6 | Ship | paper → shadow → small live | Each step below | **open** |

## Module boundaries (phase 3)

| File | Owns | Never does |
|---|---|---|
| `src/urhus_agent/config.py` | `HardLimits`, `PolicyParams`, `CostModel` | read anything from a model |
| `src/urhus_agent/state_engine.py` | book → snapshot under 400 tokens, causal clock | call a model or a broker |
| `src/urhus_agent/jev.py` | schema validation, Jev HTTP client, strict answer parsing | hold thresholds or sizes |
| `src/urhus_agent/policy.py` | gates, calibration map, fractional Kelly | place orders |
| `src/urhus_agent/risk.py` | drawdown, daily loss, caps, latched kill switch | accept model output |
| `src/urhus_agent/execution.py` | `GuardedBroker` (risk check inside `submit`), `PaperBroker` | expose an unguarded path |
| `src/urhus_agent/brain.py` | escalation queue, stand-down, optional Opus reviewer | let a verdict trade or size |
| `src/urhus_agent/loop.py` | per-bar orchestration, code-only exits, journal | compute market maths |
| `src/urhus_agent/review.py` | Brier, calibration buckets, misses, brain brief | touch limits or loosen gates |
| `src/urhus_agent/cli.py` | `validate`, `paper`, `review`, `kill` | — |
| `scripts/nightly.sh` | the overnight loop and its gate | promote schema text unattended |

## Phase 6 — ship, step by step

1. **Paper with real Jev.** Provide `TYPESAFE_API_KEY`; run `urhus-agent paper --judge jev` for
   at least two weeks. With no calibration the agent sizes at zero by design, so this period
   produces shadow outcomes only. *Gate: review the first nightly summaries.*
2. **Calibration promotion.** Copy `runtime/review/<date>/calibration.candidate.json` to
   `runtime/calibration.json` once buckets have ≥ 30 resolved outcomes each and the Brier score
   beats the base rate out of sample. *Gate: operator copies the file.*
3. **Paper with size.** Two more weeks; compare paper fills against the cost model.
   *Gate: paper P&L after assumed costs, max drawdown, number of kill-switch events.*
4. **Live adapter.** Write `LiveBroker` for the chosen venue behind `GuardedBroker`, with
   exchange-side stop orders and reconciliation against exchange positions. Not built in v0.1.
   *Gate: code review, venue credentials issued with trade-only scope and no withdrawal right.*
5. **Small live.** Start at a size where the 15% drawdown limit is an amount you can lose.

## Nightly loop (runs every night after phase 6 step 1)

`scripts/nightly.sh review` → writes `runtime/review/<date>/{summary.json,
calibration.candidate.json,brain_brief.md}`. The brain (a scheduled Claude session) reads the
brief and drafts `schemas/jev/candidates/<SYM>.json`. `scripts/nightly.sh gate` validates the
candidates and runs the test suite. Promotion of schema wording into `schemas/jev/` is a commit
the operator approves; nothing rewrites live schemas unattended.
