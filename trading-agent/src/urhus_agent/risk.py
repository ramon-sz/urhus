"""Hard deterministic risk layer.

Nothing in this module takes a model output as input. ``RiskLayer.check`` is called by
``GuardedBroker.submit`` itself, so there is no code path that reaches a broker without
passing it. The kill switch is latched on disk: once armed it survives restarts and
only a human removing the latch file re-enables risk-increasing orders.
"""
from __future__ import annotations

import json
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path

from .config import HardLimits

DAY_MS = 86_400_000


@dataclass(frozen=True)
class Order:
    symbol: str
    side: str            # "buy" | "sell"
    qty: float           # base units, > 0
    ts: int              # decision time, ms
    ref_px: float        # mid at decision time
    reduce_only: bool = False
    reason: str = ""


@dataclass(frozen=True)
class Account:
    equity: float
    positions: dict      # symbol -> signed qty
    marks: dict          # symbol -> mid


@dataclass(frozen=True)
class Verdict:
    ok: bool
    reason: str = ""


@dataclass
class RiskLayer:
    limits: HardLimits
    latch_path: Path
    peak_equity: float = 0.0
    day: int = -1
    day_start_equity: float = 0.0
    daily_halt_day: int = -2
    _order_ts: deque = field(default_factory=deque)

    # ---- kill switch ------------------------------------------------------
    def killed(self) -> bool:
        return self.latch_path.exists()

    def arm_kill(self, reason: str, ts: int) -> None:
        if not self.killed():
            self.latch_path.parent.mkdir(parents=True, exist_ok=True)
            self.latch_path.write_text(json.dumps({"reason": reason, "ts": ts}))

    # ---- bookkeeping ------------------------------------------------------
    def mark(self, ts: int, equity: float) -> None:
        """Feed equity on every tick. Arms the switches the moment a limit is crossed."""
        day = ts // DAY_MS
        if day != self.day:
            self.day, self.day_start_equity = day, equity
        self.peak_equity = max(self.peak_equity, equity)
        if self.peak_equity > 0 and 1 - equity / self.peak_equity >= self.limits.max_drawdown:
            self.arm_kill(f"drawdown {1 - equity / self.peak_equity:.4f} >= {self.limits.max_drawdown}", ts)
        if self.day_start_equity > 0 and 1 - equity / self.day_start_equity >= self.limits.max_daily_loss:
            self.daily_halt_day = day

    def halted(self, ts: int) -> str:
        if self.killed():
            return "kill switch armed"
        if ts // DAY_MS == self.daily_halt_day:
            return "daily loss limit hit"
        return ""

    # ---- the gate ---------------------------------------------------------
    def check(self, order: Order, acct: Account, spread_bps: float, book_age_ms: int) -> Verdict:
        L = self.limits
        if order.qty <= 0 or order.ref_px <= 0 or order.side not in ("buy", "sell"):
            return Verdict(False, "malformed order")
        if not (acct.equity > 0):
            return Verdict(False, "non-positive equity")
        self.mark(order.ts, acct.equity)
        pos = acct.positions.get(order.symbol, 0.0)
        signed = order.qty if order.side == "buy" else -order.qty
        new_pos = pos + signed
        reducing = abs(new_pos) < abs(pos) and (new_pos == 0 or (new_pos > 0) == (pos > 0))
        if order.reduce_only and not reducing:
            return Verdict(False, "reduce_only order would not reduce")
        halt = self.halted(order.ts)
        if halt and not reducing:
            return Verdict(False, halt)
        if book_age_ms > L.max_book_age_ms:
            return Verdict(False, f"stale book {book_age_ms}ms")
        if reducing:
            return Verdict(True)                 # exits are always allowed on a fresh book
        if spread_bps > L.max_spread_bps:
            return Verdict(False, f"spread {spread_bps:.1f}bps too wide")
        while self._order_ts and self._order_ts[0] <= order.ts - 3_600_000:
            self._order_ts.popleft()
        if len(self._order_ts) >= L.max_orders_per_hour:
            return Verdict(False, "order rate limit")
        notional = order.qty * order.ref_px
        if notional > L.max_order_pct * acct.equity * (1 + 1e-9):
            return Verdict(False, "order notional above cap")
        if abs(new_pos) * order.ref_px > L.max_position_pct * acct.equity * (1 + 1e-9):
            return Verdict(False, "position cap")
        gross = sum(abs(q) * acct.marks.get(s, 0.0) for s, q in acct.positions.items() if s != order.symbol)
        if gross + abs(new_pos) * order.ref_px > L.max_gross_pct * acct.equity * (1 + 1e-9):
            return Verdict(False, "gross exposure cap")
        self._order_ts.append(order.ts)
        return Verdict(True)

    def max_addable_notional(self, symbol: str, acct: Account) -> float:
        """Room left under every notional cap; policy sizes within this, check() re-verifies."""
        L = self.limits
        marks = acct.marks
        cur = abs(acct.positions.get(symbol, 0.0)) * marks.get(symbol, 0.0)
        gross = sum(abs(q) * marks.get(s, 0.0) for s, q in acct.positions.items())
        return max(0.0, min(L.max_order_pct * acct.equity,
                            L.max_position_pct * acct.equity - cur,
                            L.max_gross_pct * acct.equity - gross))
