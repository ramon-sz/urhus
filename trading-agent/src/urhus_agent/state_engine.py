"""Deterministic state engine: order book events in, one compact numeric snapshot out.

Causality contract
------------------
* Every input carries an exchange timestamp ``ts`` (ms). The engine keeps a clock
  ``self.now`` equal to the largest ``ts`` it has accepted.
* An event with ``ts < self.now`` is rejected (counted in ``stale_dropped``); it can
  never rewrite the past.
* ``snapshot(as_of)`` requires ``as_of >= self.now`` and uses only accepted events,
  all of which have ``ts <= as_of``. Bar statistics use *closed* bars only: the bar
  containing ``as_of`` is still forming and is excluded.
* Consequence (tested): the snapshot at time T is identical whether or not events
  after T are later fed to a copy of the engine.

All arithmetic happens here. The model never computes mid, spread, imbalance,
volatility, inventory or drawdown; it only reads them.
"""
from __future__ import annotations

import json
import math
from collections import deque
from dataclasses import dataclass, field

MAX_SNAPSHOT_CHARS = 1000          # hard cap enforced on every snapshot
CHARS_PER_TOKEN_FLOOR = 2.5        # conservative estimate for digit-heavy JSON


class CausalityError(ValueError):
    """Raised when a caller asks for a snapshot in the engine's past."""


@dataclass(frozen=True)
class BookEvent:
    ts: int                                   # exchange time, ms
    bids: tuple[tuple[float, float], ...]     # (price, size), best first
    asks: tuple[tuple[float, float], ...]


@dataclass
class _Bar:
    start: int
    close: float


@dataclass
class StateEngine:
    symbol: str
    bar_ms: int = 60_000
    max_bars: int = 300
    now: int = 0
    stale_dropped: int = 0
    _book: BookEvent | None = None
    _bars: deque = field(default_factory=deque)       # closed bars
    _cur: _Bar | None = None                          # forming bar
    _updates_in_bar: int = 0
    _updates_last_bar: int = 0
    # account state, pushed by the broker with its own timestamps
    _position: float = 0.0
    _entry_px: float = 0.0
    _equity: float = 0.0
    _peak_equity: float = 0.0
    _day_start_equity: float = 0.0
    _day: int = -1

    # ---- inputs -----------------------------------------------------------
    def on_book(self, ev: BookEvent) -> bool:
        if ev.ts < self.now:
            self.stale_dropped += 1
            return False
        if not ev.bids or not ev.asks or ev.bids[0][0] >= ev.asks[0][0]:
            self.stale_dropped += 1          # crossed or empty book: unusable
            return False
        self.now = ev.ts
        self._book = ev
        self._roll_bars(ev.ts, _mid(ev))
        self._updates_in_bar += 1
        return True

    def on_account(self, ts: int, position: float, entry_px: float, equity: float) -> bool:
        if ts < self.now:
            self.stale_dropped += 1
            return False
        self.now = ts
        self._position, self._entry_px, self._equity = position, entry_px, equity
        self._peak_equity = max(self._peak_equity, equity)
        day = ts // 86_400_000
        if day != self._day:
            self._day, self._day_start_equity = day, equity
        return True

    def _roll_bars(self, ts: int, mid: float) -> None:
        start = ts - ts % self.bar_ms
        if self._cur is None:
            self._cur = _Bar(start, mid)
        elif start > self._cur.start:
            self._bars.append(self._cur)
            while len(self._bars) > self.max_bars:
                self._bars.popleft()
            self._updates_last_bar, self._updates_in_bar = self._updates_in_bar, 0
            self._cur = _Bar(start, mid)
        else:
            self._cur.close = mid

    # ---- derived ----------------------------------------------------------
    def _closes(self) -> list[float]:
        return [b.close for b in self._bars]

    def _ret_bps(self, n: int) -> float | None:
        c = self._closes()
        if len(c) <= n:
            return None
        return (c[-1] / c[-1 - n] - 1) * 1e4

    def _rv_bps(self, n: int) -> float | None:
        """Realised volatility: stdev of the last n closed-bar log returns, in bps per bar."""
        c = self._closes()
        if len(c) < n + 1:
            return None
        r = [math.log(c[i] / c[i - 1]) for i in range(len(c) - n, len(c))]
        m = sum(r) / n
        return math.sqrt(sum((x - m) ** 2 for x in r) / n) * 1e4

    def ready(self) -> bool:
        return self._book is not None and len(self._bars) >= 16

    def snapshot(self, as_of: int) -> dict:
        if as_of < self.now:
            raise CausalityError(f"as_of {as_of} is before engine clock {self.now}")
        if self._book is None:
            raise CausalityError("no book yet")
        b = self._book
        bid, bsz = b.bids[0]
        ask, asz = b.asks[0]
        mid = (bid + ask) / 2
        l5b = sum(s for _, s in b.bids[:5])
        l5a = sum(s for _, s in b.asks[:5])
        micro = (bid * asz + ask * bsz) / (bsz + asz) if bsz + asz else mid
        band = mid * 0.001                                 # depth within 10 bps of mid
        dep_b = sum(p * s for p, s in b.bids if p >= mid - band)
        dep_a = sum(p * s for p, s in b.asks if p <= mid + band)
        eq = self._equity
        notional = self._position * mid
        snap = {
            "sym": self.symbol,
            "ts": as_of,
            "age_ms": as_of - b.ts,
            "mid": _sig(mid),
            "spr_bps": _r((ask - bid) / mid * 1e4, 2),
            "imb1": _r((bsz - asz) / (bsz + asz), 3) if bsz + asz else 0.0,
            "imb5": _r((l5b - l5a) / (l5b + l5a), 3) if l5b + l5a else 0.0,
            "micro_bps": _r((micro - mid) / mid * 1e4, 2),
            "dep10_bid_usd": round(dep_b),
            "dep10_ask_usd": round(dep_a),
            "ret1_bps": _r(self._ret_bps(1), 1),
            "ret5_bps": _r(self._ret_bps(5), 1),
            "ret15_bps": _r(self._ret_bps(15), 1),
            "ret60_bps": _r(self._ret_bps(60), 1),
            "rv15_bps": _r(self._rv_bps(15), 1),
            "rv60_bps": _r(self._rv_bps(60), 1),
            "upd_last_bar": self._updates_last_bar,
            "bars": len(self._bars),
            "pos_pct_eq": _r(notional / eq * 100, 2) if eq else 0.0,
            "upnl_bps": _r((mid / self._entry_px - 1) * 1e4 * (1 if self._position > 0 else -1), 1)
            if self._position and self._entry_px else 0.0,
            "dd_pct": _r((1 - eq / self._peak_equity) * 100, 2) if self._peak_equity else 0.0,
            "day_pnl_pct": _r((eq / self._day_start_equity - 1) * 100, 2) if self._day_start_equity else 0.0,
        }
        text = encode(snap)
        if len(text) > MAX_SNAPSHOT_CHARS:
            raise ValueError(f"snapshot is {len(text)} chars, cap is {MAX_SNAPSHOT_CHARS}")
        return snap


def encode(snap: dict) -> str:
    return json.dumps(snap, separators=(",", ":"), allow_nan=False)


def estimate_tokens(snap: dict) -> int:
    """Upper-bound ESTIMATE. The exact count is Jev's ``usage.input_tokens`` (which also
    includes the questions); the journal records it so the estimate can be audited."""
    return math.ceil(len(encode(snap)) / CHARS_PER_TOKEN_FLOOR)


def _mid(ev: BookEvent) -> float:
    return (ev.bids[0][0] + ev.asks[0][0]) / 2


def _r(x: float | None, n: int) -> float | None:
    return None if x is None else round(x, n)


def _sig(x: float, n: int = 7) -> float:
    return float(f"{x:.{n}g}")
