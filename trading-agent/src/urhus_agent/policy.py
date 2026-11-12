"""Gates and sizing. Jev judges; this module decides.

Fire only when ALL hold:
  setup_quality >= 2, direction confidence > 0.80, risk_state == safe      (spec gates)
  direction is long/short and allowed by the finalist's thesis side
  regime != crisis, toxic_flow below cap, edge after costs > 0             (code gates)
Escalate to the brain (and do not trade) when direction confidence < 0.60 or regime == crisis.

Sizing is fractional Kelly on a CALIBRATED win probability, capped at quarter Kelly,
then clipped by the risk layer's remaining notional room.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .config import CostModel, PolicyParams
from .jev import Judgement, Schema


@dataclass(frozen=True)
class Calibration:
    """Maps Jev's direction probability to an estimated trade win rate, where a win means
    the take-profit level is reached before the stop (the same event review.py measures).

    Until the nightly review has fitted a bucket on at least ``min_samples`` resolved
    decisions, the win rate used is the break-even rate for the trade's payoff ratio, so
    Kelly is exactly zero and the agent does not trade. A 2:1 reward-to-risk target is not
    an edge by itself: on a driftless price the 2R level is reached first only one time in
    three. The agent must earn its size from its own measured hit rate.
    """
    buckets: tuple[tuple[float, float, float, int], ...] = ()   # (lo, hi, win_rate, n)
    min_samples: int = 30

    def win_prob(self, p: float, breakeven: float) -> float:
        for lo, hi, wr, n in self.buckets:
            if lo <= p < hi or (hi >= 1.0 and p == 1.0):
                if n >= self.min_samples:
                    return min(wr, p)            # calibration may only lower the model's own number
                break
        return breakeven

    @staticmethod
    def from_dict(d: dict) -> "Calibration":
        return Calibration(tuple(tuple(b) for b in d.get("buckets", ())),
                           int(d.get("min_samples", 30)))


@dataclass(frozen=True)
class Decision:
    action: str                    # "enter" | "hold" | "escalate"
    side: str = ""                 # "long" | "short"
    notional: float = 0.0
    stop_bps: float = 0.0
    take_bps: float = 0.0
    win_prob: float = 0.0
    kelly: float = 0.0
    blocked_by: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict:
        return dict(self.__dict__)


MIN_KELLY = 1e-6      # below this the edge is indistinguishable from zero


def kelly_fraction(p: float, b: float) -> float:
    """Full-Kelly fraction of capital to risk for win prob p and net payoff ratio b."""
    if b <= 0:
        return 0.0
    return (p * b - (1 - p)) / b


def decide(j: Judgement, schema: Schema, snap: dict, equity: float, room_notional: float,
           params: PolicyParams, costs: CostModel, cal: Calibration) -> Decision:
    if j.regime == "crisis" or j.direction_conf < params.escalate_below_confidence:
        why = "regime_crisis" if j.regime == "crisis" else "low_confidence"
        return Decision("escalate", blocked_by=(why,))

    blocked = []
    if j.setup_quality < params.min_setup_quality:
        blocked.append("setup_quality")
    if not j.direction_conf > params.min_direction_confidence:
        blocked.append("direction_confidence")
    if j.risk_state != "safe":
        blocked.append("risk_state")
    if j.direction == "neutral":
        blocked.append("neutral")
    elif j.direction not in schema.allowed_sides:
        blocked.append("side_not_in_thesis")
    if j.toxic_flow > params.max_toxic_flow:
        blocked.append("toxic_flow")

    rv = snap.get("rv15_bps")
    spread = snap.get("spr_bps")
    if rv is None or spread is None:
        blocked.append("insufficient_history")
        return Decision("hold", blocked_by=tuple(blocked))

    stop = min(params.max_stop_bps, max(params.min_stop_bps, params.stop_vol_mult * rv * 15 ** 0.5))
    take = params.reward_risk * stop
    cost = costs.round_trip_bps(spread)
    b = (take - cost) / (stop + cost)                 # payoff ratio net of fees, slippage, spread
    p = cal.win_prob(j.direction_prob, 1 / (1 + b) if b > 0 else 1.0)
    f = min(kelly_fraction(p, b), 1.0) * params.kelly_fraction_cap
    if f <= MIN_KELLY:
        blocked.append("no_edge_after_costs")
    if blocked:
        return Decision("hold", j.direction if j.direction != "neutral" else "", stop_bps=stop,
                        take_bps=take, win_prob=p, kelly=max(f, 0.0), blocked_by=tuple(blocked))

    risk_capital = f * equity                          # capital lost if the stop is hit
    notional = min(risk_capital / ((stop + cost) / 1e4), room_notional)
    if notional <= 0:
        return Decision("hold", j.direction, blocked_by=("no_risk_room",))
    return Decision("enter", j.direction, notional, stop, take, p, f)
