"""Command line: paper loop on live Hyperliquid books, nightly review, schema validation.

  python -m urhus_agent.cli validate
  python -m urhus_agent.cli paper --symbols BTC,HYPE --minutes 30 [--judge jev|dry-run] [--brain]
  python -m urhus_agent.cli review --journal runtime/journal.jsonl --out runtime/review/<date>
  python -m urhus_agent.cli kill "reason"        # arm the kill switch by hand
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

from . import review as review_mod
from .brain import Escalations, opus_reviewer
from .config import CostModel, HardLimits
from .execution import GuardedBroker, PaperBroker
from .jev import DryRunJudge, JevClient, load_all
from .loop import Agent, Journal
from .policy import Calibration
from .risk import RiskLayer
from .state_engine import BookEvent

ROOT = Path(__file__).resolve().parents[2]
HL_INFO = "https://api.hyperliquid.xyz/info"


def fetch_book(coin: str, timeout: float = 5.0) -> BookEvent:
    req = urllib.request.Request(HL_INFO, data=json.dumps({"type": "l2Book", "coin": coin}).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.loads(r.read())
    bids, asks = d["levels"]
    lv = lambda side: tuple((float(x["px"]), float(x["sz"])) for x in side[:20])
    return BookEvent(int(d["time"]), lv(bids), lv(asks))


def build_agent(runtime: Path, judge_kind: str, equity: float, use_brain: bool) -> Agent:
    schemas = load_all(ROOT / "schemas" / "jev")
    judge = JevClient() if judge_kind == "jev" else DryRunJudge()
    costs = CostModel()
    risk = RiskLayer(HardLimits(), runtime / "KILL_SWITCH")
    cal_path = runtime / "calibration.json"
    cal = Calibration.from_dict(json.loads(cal_path.read_text())) if cal_path.exists() else Calibration()
    esc = Escalations(runtime / "escalations.jsonl", opus_reviewer() if use_brain else None)
    return Agent(schemas, judge, GuardedBroker(PaperBroker(equity, costs), risk),
                 Journal(runtime / "journal.jsonl"), esc, costs=costs, calibration=cal)


def cmd_paper(a: argparse.Namespace) -> int:
    runtime = Path(a.runtime)
    agent = build_agent(runtime, a.judge, a.equity, a.brain)
    symbols = [s for s in a.symbols.split(",") if s in agent.schemas]
    deadline = time.time() + a.minutes * 60
    errors = 0
    while time.time() < deadline:
        for sym in symbols:
            try:
                agent.on_book(sym, fetch_book(sym), int(time.time() * 1000))
            except Exception as e:                      # feed errors never crash the loop
                errors += 1
                agent.journal.write("feed_error", ts=int(time.time() * 1000), symbol=sym, error=repr(e))
        time.sleep(a.poll_s)
    pb = agent.broker.broker
    print(json.dumps({"equity": pb.equity(), "positions": pb.positions, "feed_errors": errors,
                      "killed": agent.broker.risk.killed(),
                      "stale_dropped": {s: e.stale_dropped for s, e in agent.engines.items()}}))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="urhus-agent")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    pp = sub.add_parser("paper")
    pp.add_argument("--symbols", default="BTC,ETH,HYPE,PUMP,SKY,AAVE,UNI,ENA")
    pp.add_argument("--minutes", type=float, default=60)
    pp.add_argument("--poll-s", type=float, default=2.0)
    pp.add_argument("--equity", type=float, default=10_000)
    pp.add_argument("--judge", choices=("jev", "dry-run"), default="jev")
    pp.add_argument("--brain", action="store_true")
    pp.add_argument("--runtime", default=str(ROOT / "runtime"))
    rp = sub.add_parser("review")
    rp.add_argument("--journal", default=str(ROOT / "runtime" / "journal.jsonl"))
    rp.add_argument("--out", required=True)
    kp = sub.add_parser("kill")
    kp.add_argument("reason")
    kp.add_argument("--runtime", default=str(ROOT / "runtime"))
    a = p.parse_args(argv)
    if a.cmd == "validate":
        s = load_all(ROOT / "schemas" / "jev")
        print("valid:", ", ".join(f"{k} v{v.version} {'/'.join(v.allowed_sides)}" for k, v in s.items()))
        return 0
    if a.cmd == "paper":
        return cmd_paper(a)
    if a.cmd == "review":
        print(json.dumps(review_mod.run(a.journal, a.out), indent=2))
        return 0
    if a.cmd == "kill":
        RiskLayer(HardLimits(), Path(a.runtime) / "KILL_SWITCH").arm_kill(a.reason, int(time.time() * 1000))
        print("kill switch armed")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
