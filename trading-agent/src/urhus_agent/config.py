"""Hard limits and tunables.

HardLimits is the only place the non-negotiable numbers live. It is frozen, it is
never read from a model response, and the nightly review has no write path to it.
Changing a value here is a code change that goes through review and an operator gate.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HardLimits:
    max_drawdown: float = 0.15            # peak-to-trough equity; breach latches the kill switch
    max_daily_loss: float = 0.03          # of start-of-day equity; breach halts until next UTC day
    max_position_pct: float = 0.20        # per-symbol notional / equity
    max_gross_pct: float = 0.60           # sum of |notional| / equity
    max_order_pct: float = 0.10           # single order notional / equity
    max_spread_bps: float = 25.0          # refuse to cross a wider book
    max_book_age_ms: int = 5_000          # refuse to trade on stale data
    max_orders_per_hour: int = 30         # runaway-loop guard


@dataclass(frozen=True)
class PolicyParams:
    """Gate thresholds. Tunable by review only in the tightening direction (see review.py)."""
    min_setup_quality: float = 2.0        # Score 0..3
    min_direction_confidence: float = 0.80
    escalate_below_confidence: float = 0.60
    max_toxic_flow: float = 0.50          # Noul probability
    kelly_fraction_cap: float = 0.25      # quarter Kelly
    reward_risk: float = 2.0              # take-profit distance / stop distance
    stop_vol_mult: float = 2.0            # stop distance = mult * 15-bar realised vol
    min_stop_bps: float = 40.0
    max_stop_bps: float = 400.0
    max_hold_bars: int = 240


@dataclass(frozen=True)
class CostModel:
    """Per-side costs in bps. Defaults are ASSUMPTIONS to be replaced with measured fills."""
    taker_fee_bps: float = 4.5            # Hyperliquid base taker tier (assumption; verify for your tier)
    slippage_bps: float = 2.0             # beyond the touch (assumption)

    def round_trip_bps(self, spread_bps: float) -> float:
        return 2 * (self.taker_fee_bps + self.slippage_bps) + spread_bps
