"""The live loop: one tick per closed bar per symbol.

book event -> state engine -> snapshot -> Jev -> policy gates -> risk layer -> broker.
Exits (stop, take-profit, time stop, kill) are pure code and never consult the model.
Every tick is journaled, including decisions that did not trade.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .brain import Escalations
from .config import CostModel, PolicyParams
from .execution import GuardedBroker
from .jev import JevError, Judge, Schema
from .policy import Calibration, decide
from .risk import Order
from .state_engine import BookEvent, StateEngine, estimate_tokens


@dataclass
class Journal:
    path: Path

    def write(self, kind: str, **rec) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a") as f:
            f.write(json.dumps({"kind": kind, **rec}) + "\n")


@dataclass
class OpenTrade:
    side: str
    entry_px: float
    stop_px: float
    take_px: float
    opened_bar: int


@dataclass
class Agent:
    schemas: dict[str, Schema]
    judge: Judge
    broker: GuardedBroker
    journal: Journal
    escalations: Escalations
    params: PolicyParams = field(default_factory=PolicyParams)
    costs: CostModel = field(default_factory=CostModel)
    calibration: Calibration = field(default_factory=Calibration)
    engines: dict[str, StateEngine] = field(default_factory=dict)
    trades: dict[str, OpenTrade] = field(default_factory=dict)
    _last_bar: dict = field(default_factory=dict)

    def on_book(self, symbol: str, ev: BookEvent, recv_ms: int | None = None) -> None:
        """``recv_ms`` is the local receive time. Book age (and so the stale-data limit) is
        measured against it; without it the age would compare the exchange clock to itself."""
        eng = self.engines.setdefault(symbol, StateEngine(symbol))
        if not eng.on_book(ev):
            return
        pb = self.broker.broker
        pb.on_quote(symbol, ev.bids[0][0], ev.asks[0][0])
        equity = pb.equity()
        self.broker.risk.mark(ev.ts, equity)
        eng.on_account(ev.ts, pb.positions.get(symbol, 0.0), pb.entry_px.get(symbol, 0.0), equity)
        snap_fast = eng.snapshot(max(ev.ts, recv_ms or 0))
        self._manage_exit(symbol, ev.ts, snap_fast, len(eng._bars))
        bar = ev.ts // eng.bar_ms
        if bar == self._last_bar.get(symbol) or not eng.ready():
            return
        self._last_bar[symbol] = bar
        self._decide(symbol, ev.ts, snap_fast, len(eng._bars))

    # ---- exits: code only -------------------------------------------------
    def _manage_exit(self, symbol: str, ts: int, snap: dict, bar_idx: int) -> None:
        t = self.trades.get(symbol)
        pos = self.broker.broker.positions.get(symbol, 0.0)
        if not pos:
            self.trades.pop(symbol, None)
            return
        mid = snap["mid"]
        why = ""
        if self.broker.risk.halted(ts):
            why = "risk_halt_flatten"
        elif t is None:
            why = "orphan_position"
        elif (t.side == "long" and mid <= t.stop_px) or (t.side == "short" and mid >= t.stop_px):
            why = "stop"
        elif (t.side == "long" and mid >= t.take_px) or (t.side == "short" and mid <= t.take_px):
            why = "take_profit"
        elif bar_idx - t.opened_bar >= self.params.max_hold_bars:
            why = "time_stop"
        if why:
            order = Order(symbol, "sell" if pos > 0 else "buy", abs(pos), ts, mid, reduce_only=True, reason=why)
            verdict, fill = self.broker.submit(order, snap["spr_bps"], snap["age_ms"])
            self.journal.write("exit", ts=ts, symbol=symbol, reason=why, ok=verdict.ok,
                               risk_reason=verdict.reason, fill=fill.__dict__ if fill else None,
                               equity=self.broker.broker.equity())
            if fill:
                self.trades.pop(symbol, None)

    # ---- entries ----------------------------------------------------------
    def _decide(self, symbol: str, ts: int, snap: dict, bar_idx: int) -> None:
        schema = self.schemas[symbol]
        rec = {"ts": ts, "symbol": symbol, "schema_version": schema.version, "snapshot": snap,
               "snapshot_tokens_est": estimate_tokens(snap)}
        halt = self.broker.risk.halted(ts)
        if halt:
            self.journal.write("decision", **rec, action="hold", blocked_by=["risk_halt"], halt=halt)
            return
        try:
            j = self.judge.judge(schema, snap)
        except JevError as e:
            self.journal.write("decision", **rec, action="hold", blocked_by=["jev_error"], error=str(e))
            return
        acct = self.broker.broker.account()
        room = self.broker.risk.max_addable_notional(symbol, acct)
        d = decide(j, schema, snap, acct.equity, room, self.params, self.costs, self.calibration)
        rec.update(judgement=j.to_dict(), decision=d.to_dict(), action=d.action, blocked_by=list(d.blocked_by))
        if d.action == "escalate":
            self.escalations.raise_(ts, symbol, d.blocked_by[0], snap, j.to_dict(), schema.thesis)
        elif d.action == "enter":
            if self.escalations.standing_down(symbol, ts):
                rec.update(action="hold", blocked_by=["brain_stand_down"])
            elif symbol in self.trades or acct.positions.get(symbol):
                rec.update(action="hold", blocked_by=["already_in_position"])
            else:
                mid = snap["mid"]
                order = Order(symbol, "buy" if d.side == "long" else "sell", d.notional / mid, ts, mid,
                              reason="entry")
                verdict, fill = self.broker.submit(order, snap["spr_bps"], snap["age_ms"])
                rec.update(risk_ok=verdict.ok, risk_reason=verdict.reason, fill=fill.__dict__ if fill else None)
                if fill:
                    sgn = 1 if d.side == "long" else -1
                    self.trades[symbol] = OpenTrade(d.side, fill.px, fill.px * (1 - sgn * d.stop_bps / 1e4),
                                                    fill.px * (1 + sgn * d.take_bps / 1e4), bar_idx)
                else:
                    rec.update(action="hold", blocked_by=["risk_layer"])
        rec["equity"] = self.broker.broker.equity()
        self.journal.write("decision", **rec)
