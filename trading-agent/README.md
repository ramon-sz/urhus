# urhus-agent

An autonomous crypto trading agent in two layers that are never blurred:

- **Brain** — Claude Opus 5.5. Slow and deep: research, schema wording, escalations, nightly review.
- **Reflex** — Jev (TypeSafe's System One model). One call per symbol per one-minute bar:
  a numeric snapshot in, five typed answers out.
- **Code** owns every threshold, size, and side effect. Models only judge.

**Status: v0.1, paper only.** There is no live order placement in this repository, and with
no calibration data the agent sizes every trade at zero. That is deliberate; see "Shipping".

## Architecture

```
order book ──▶ state_engine ──▶ snapshot (<400 tokens, causal)
                                    │
                                    ▼
                         Jev: regime · direction · toxic_flow · setup_quality · risk_state
                                    │
                                    ▼
          policy: gates ─▶ calibrated win rate ─▶ quarter-Kelly size
             │  └─ conf < 0.60 or regime = crisis ─▶ brain (Opus 5.5): stand down / resume
             ▼
          risk layer (inside GuardedBroker.submit) ─▶ broker ─▶ journal ─▶ nightly review
```

### Entry gates (`src/urhus_agent/policy.py`)
Fire only when all hold: `setup_quality ≥ 2`, direction confidence `> 0.80`, `risk_state = safe`
(the three spec gates), plus code gates: direction is long/short and permitted by the
finalist's thesis, regime is not crisis, `toxic_flow ≤ 0.5`, and Kelly after costs is positive.

### Sizing
`f = min(Kelly(p, b), 1) × 0.25`, where `b` is the take-profit/stop ratio **net of fees,
slippage and spread**, and `p` is a win rate taken from a calibration map fitted on the agent's
own resolved outcomes. Jev's `confidence` and `probabilities` are not used as `p` directly:
per TypeSafe's docs, confidence measures how concentrated the answer distribution is, not the
chance the answer is right, and neither is the chance a trade reaches its target before its
stop. Until a calibration bucket has 30 resolved outcomes, `p` is the break-even rate and the
size is zero.

### Hard limits (`src/urhus_agent/config.py`, enforced in `risk.py`)
| Limit | Value | On breach |
|---|---|---|
| Max drawdown from peak equity | 15% | kill switch latches on disk; positions flattened; only a human removing `runtime/KILL_SWITCH` re-enables entries |
| Max daily loss | 3% | entries halted until the next UTC day; positions flattened |
| Position per symbol / gross / single order | 20% / 60% / 10% of equity | order rejected |
| Spread / book age / order rate | 25 bps / 5 s / 30 per hour | order rejected |

The risk check lives inside `GuardedBroker.submit`, so no caller can reach a broker around it.
Exits (stop, take-profit, time stop, risk flatten) are code and never ask a model. Jev's
`risk_state` can only make the agent stricter. A brain verdict can only keep or lift a
stand-down. Schemas that contain trading parameters are rejected by the validator.

### State engine (`src/urhus_agent/state_engine.py`)
Computes mid, spread, imbalance (1 and 5 levels), microprice, depth, returns, realised
volatility, inventory, unrealised P&L, drawdown and day P&L. Events older than the engine clock
are dropped; bar statistics use closed bars only; a snapshot cannot be requested for the past.
The snapshot is capped at 1,000 characters, which bounds it under 400 tokens at a conservative
2.5 characters per token (an estimate; Jev's `usage.input_tokens` is recorded for audit).

## Run

```bash
python -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/python -m pytest -q                       # 45 tests
.venv/bin/python scripts/compile_schemas.py         # regenerate schemas/jev/*.json
.venv/bin/python -m urhus_agent.cli validate
export TYPESAFE_API_KEY=...                         # from console.typesafe.ai
.venv/bin/python -m urhus_agent.cli paper --symbols BTC,ETH,HYPE --minutes 600
scripts/nightly.sh review && scripts/nightly.sh gate
.venv/bin/python -m urhus_agent.cli kill "manual stop"
```

`--judge dry-run` replaces Jev with a fixed rule so the plumbing can be exercised without a
key. It is not a model and its results are not evidence of anything. `--brain` enables the
Opus reviewer on escalations (`pip install -e '.[brain]'` and Anthropic credentials).

Market data is polled from Hyperliquid's public `l2Book` endpoint.

## Known limits of v0.1
- No live broker, no exchange-side stops, no position reconciliation.
- REST polling every few seconds, not a websocket: "every block" is approximated per poll.
- No backtest on historical order books; nothing here demonstrates edge.
- Cost model numbers are assumptions until measured against real fills.
- Jev sees only microstructure numbers, so it judges timing; fundamentals enter solely through
  which side each schema allows, which is refreshed only when the research is redone.
- The Opus reviewer was written against the SDK documentation but not called (no credentials
  in the build environment). It has no refusal fallback configured; a refusal means stand-down.
- AgenKit was not installed (paid licence key required). See `docs/agenkit/BUILD_PLAN.md`.

## Shipping
`docs/agenkit/BUILD_PLAN.md` lists the six phases and the operator gates. Research and
finalists are in `research/2026-11-12-market-research.md`.
