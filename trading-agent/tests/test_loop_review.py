import json
from pathlib import Path

from urhus_agent import review
from urhus_agent.brain import Escalations
from urhus_agent.config import CostModel, HardLimits
from urhus_agent.execution import GuardedBroker, PaperBroker
from urhus_agent.jev import JevError, Judgement, load_all
from urhus_agent.loop import Agent, Journal
from urhus_agent.policy import Calibration
from urhus_agent.risk import RiskLayer
from conftest import make_book, stream

SCHEMAS = load_all(Path(__file__).resolve().parents[1] / "schemas" / "jev")
MAX = dict(regime="trending", regime_conf=1.0, direction="long", direction_conf=1.0,
           direction_prob=1.0, toxic_flow=0.0, setup_quality=3.0, risk_state="safe")


class FixedJudge:
    def __init__(self, **kw):
        self.kw, self.calls = {**MAX, **kw}, 0

    def judge(self, schema, snapshot):
        self.calls += 1
        return Judgement(**self.kw)


class BrokenJudge:
    def judge(self, schema, snapshot):
        raise JevError("timeout")


def agent(tmp_path, judge, cal=Calibration(buckets=((0.9, 1.0, 0.7, 1000),)), reviewer=None):
    risk = RiskLayer(HardLimits(), tmp_path / "KILL")
    return Agent(SCHEMAS, judge, GuardedBroker(PaperBroker(10_000.0, CostModel()), risk),
                 Journal(tmp_path / "journal.jsonl"), Escalations(tmp_path / "esc.jsonl", reviewer),
                 calibration=cal)


def run(a, evs, sym="HYPE"):
    for e in evs:
        a.on_book(sym, e)
    return [json.loads(l) for l in (a.journal.path).read_text().splitlines()]


def test_maximally_bullish_model_cannot_exceed_position_caps(tmp_path):
    a = agent(tmp_path, FixedJudge())
    rows = run(a, stream(n_bars=60, vol_bps=1.0))
    fills = [r for r in rows if r.get("fill") and r["kind"] == "decision"]
    assert fills, "expected at least one entry"
    for r in rows:
        if "snapshot" in r:
            assert abs(r["snapshot"]["pos_pct_eq"]) <= 20.5      # 20% cap plus mark drift
    assert fills[0]["fill"]["qty"] * fills[0]["fill"]["px"] <= 0.10 * 10_000 * 1.001


def test_armed_kill_switch_beats_a_maximally_bullish_model(tmp_path):
    a = agent(tmp_path, FixedJudge())
    a.broker.risk.arm_kill("test", 0)
    rows = run(a, stream(n_bars=40))
    assert not any(r.get("fill") for r in rows)
    assert a.judge.calls == 0                                    # halted: the model is not even asked
    assert all(r["blocked_by"] == ["risk_halt"] for r in rows if r["kind"] == "decision")


def test_drawdown_breach_flattens_and_latches(tmp_path):
    a = agent(tmp_path, FixedJudge())
    evs = stream(n_bars=30, vol_bps=1.0)
    run(a, evs)
    assert a.broker.broker.positions.get("HYPE", 0) > 0
    a.broker.risk.peak_equity = a.broker.broker.equity() / 0.80  # simulate a prior peak 20% higher
    last = evs[-1]
    rows = run(a, [make_book(last.ts + 1_000, last.bids[0][0])])
    assert a.broker.risk.killed()
    assert a.broker.broker.positions.get("HYPE", 0) == 0
    assert rows[-1]["kind"] == "exit" and rows[-1]["reason"] == "risk_halt_flatten"


def test_stop_loss_exits_without_asking_the_model(tmp_path):
    a = agent(tmp_path, FixedJudge())
    evs = stream(n_bars=30, vol_bps=1.0)
    run(a, evs)
    calls = a.judge.calls
    rows = run(a, [make_book(evs[-1].ts + 500, evs[-1].bids[0][0] * 0.93)])
    assert rows[-1]["kind"] == "exit" and rows[-1]["reason"] == "stop"
    assert a.judge.calls == calls


def test_jev_failure_means_hold(tmp_path):
    rows = run(agent(tmp_path, BrokenJudge()), stream(n_bars=30))
    d = [r for r in rows if r["kind"] == "decision"]
    assert d and all(r["action"] == "hold" and r["blocked_by"] == ["jev_error"] for r in d)


def test_escalation_stands_down_and_brain_cannot_trade(tmp_path):
    seen = []

    def reviewer(rec):
        seen.append(rec)
        return {"action": "buy", "notional": 1e9, "minutes": -5}   # hostile verdict: ignored

    a = agent(tmp_path, FixedJudge(regime="crisis"), reviewer=reviewer)
    rows = run(a, stream(n_bars=30))
    assert seen and seen[0]["why"] == "regime_crisis"
    assert len(seen) == 1                                          # one escalation per stand-down window
    assert not any(r.get("fill") for r in rows)
    assert a.escalations.standing_down("HYPE", a.engines["HYPE"].now)
    assert (tmp_path / "esc.jsonl").read_text().count("\n") == 1


def test_brain_failure_keeps_stand_down(tmp_path):
    def boom(rec):
        raise RuntimeError("api down")
    a = agent(tmp_path, FixedJudge(direction_conf=0.3), reviewer=boom)
    run(a, stream(n_bars=20))
    assert a.escalations.standing_down("HYPE", a.engines["HYPE"].now)


def test_review_brier_and_outputs(tmp_path):
    assert review.brier([(1.0, 1), (0.0, 0)]) == 0
    assert review.brier([(0.5, 1), (0.5, 0)]) == 0.25
    assert review.brier([]) is None
    a = agent(tmp_path, FixedJudge(direction_prob=0.95), cal=Calibration())
    run(a, stream(n_bars=120, drift_bps=6.0, vol_bps=2.0))
    s = review.run(tmp_path / "journal.jsonl", tmp_path / "rev")
    assert s["resolved"] > 50 and s["entries"] == 0                # cold start: shadow outcomes only
    assert 0 <= s["brier_direction"] <= 1
    assert s["misses"] > 0 and s["gate_blocks"]["no_edge_after_costs"]["blocked"] > 0
    assert s["max_snapshot_tokens_est"] < 400
    cal = Calibration.from_dict(json.loads((tmp_path / "rev" / "calibration.candidate.json").read_text()))
    assert cal.win_prob(0.95, 0.4) <= 0.95
    assert s["barrier_resolved"] > 0 and 0 <= s["barrier_win_rate"] <= 1
    assert "Misses" in (tmp_path / "rev" / "brain_brief.md").read_text()


def test_review_uses_only_later_rows_and_never_touches_limits():
    src = (Path(review.__file__)).read_text()
    assert "HardLimits" not in src.replace("touch HardLimits", "") and "config" not in src.split('"""', 2)[2]
    rows = [{"kind": "decision", "ts": i, "symbol": "X", "action": "hold", "blocked_by": [],
             "snapshot": {"mid": 100 + i, "spr_bps": 1.0}, "decision": {"stop_bps": 300.0, "take_bps": 600.0}, "judgement": {"direction": "long", "direction_prob": 0.9,
             "direction_conf": 0.9, "toxic_flow": 0.1, "setup_quality": 2}} for i in range(20)]
    res = review.resolve(rows, horizon=15)
    assert len(res) == 5 and all(r["dir_hit"] == 1 for r in res)   # last 15 rows have no future yet
    assert [r["win"] for r in res] == [1, 1, 1, 1, 1]              # +6% reached within the rows that follow
    for r in rows:
        r["decision"] = {"stop_bps": 5000.0, "take_bps": 9000.0}
    assert review.resolve(rows, horizon=15)[0]["win"] is None      # neither level reached yet: unresolved


def test_stale_feed_blocks_entries_using_local_receive_time(tmp_path):
    a = agent(tmp_path, FixedJudge())
    for e in stream(n_bars=40, vol_bps=1.0):
        a.on_book("HYPE", e, recv_ms=e.ts + 9_000)                 # every book arrives 9s late
    rows = [json.loads(l) for l in a.journal.path.read_text().splitlines()]
    d = [r for r in rows if r["kind"] == "decision"]
    assert d and all(r["snapshot"]["age_ms"] == 9_000 for r in d)
    assert not any(r.get("fill") for r in rows)
    assert any(r.get("risk_reason", "").startswith("stale book") for r in d)
