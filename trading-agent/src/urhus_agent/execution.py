"""Order execution. Every order goes through GuardedBroker, which calls the risk layer.

Only a paper broker ships. Live order placement is deliberately absent: it needs exchange
credentials and is the operator's gate after paper results (see docs/agenkit/BUILD_PLAN.md).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .config import CostModel
from .risk import Account, Order, RiskLayer, Verdict


@dataclass(frozen=True)
class Fill:
    symbol: str
    side: str
    qty: float
    px: float
    fee: float
    ts: int
    reason: str = ""


@dataclass
class PaperBroker:
    """Fills market orders at the far touch plus slippage and charges the taker fee."""
    cash: float
    costs: CostModel
    positions: dict = field(default_factory=dict)       # symbol -> signed qty
    entry_px: dict = field(default_factory=dict)
    marks: dict = field(default_factory=dict)
    touch: dict = field(default_factory=dict)           # symbol -> (bid, ask)

    def on_quote(self, symbol: str, bid: float, ask: float) -> None:
        self.touch[symbol] = (bid, ask)
        self.marks[symbol] = (bid + ask) / 2

    def equity(self) -> float:
        return self.cash + sum(q * self.marks.get(s, 0.0) for s, q in self.positions.items())

    def account(self) -> Account:
        return Account(self.equity(), dict(self.positions), dict(self.marks))

    def execute(self, order: Order) -> Fill:
        bid, ask = self.touch[order.symbol]
        slip = self.costs.slippage_bps / 1e4
        px = ask * (1 + slip) if order.side == "buy" else bid * (1 - slip)
        signed = order.qty if order.side == "buy" else -order.qty
        fee = order.qty * px * self.costs.taker_fee_bps / 1e4
        self.cash -= signed * px + fee
        old = self.positions.get(order.symbol, 0.0)
        new = old + signed
        if abs(new) < 1e-12:
            self.positions.pop(order.symbol, None)
            self.entry_px.pop(order.symbol, None)
        else:
            if old == 0 or (old > 0) != (new > 0):
                self.entry_px[order.symbol] = px
            elif abs(new) > abs(old):
                self.entry_px[order.symbol] = (self.entry_px[order.symbol] * abs(old) + px * order.qty) / abs(new)
            self.positions[order.symbol] = new
        return Fill(order.symbol, order.side, order.qty, px, fee, order.ts, order.reason)


@dataclass
class GuardedBroker:
    """The only object the loop is given. There is no way to place an order around risk."""
    broker: PaperBroker
    risk: RiskLayer

    def submit(self, order: Order, spread_bps: float, book_age_ms: int) -> tuple[Verdict, Fill | None]:
        verdict = self.risk.check(order, self.broker.account(), spread_bps, book_age_ms)
        if not verdict.ok:
            return verdict, None
        return verdict, self.broker.execute(order)
