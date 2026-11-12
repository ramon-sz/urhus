import json
from pathlib import Path

import pytest

from urhus_agent.config import CostModel, PolicyParams
from urhus_agent.jev import (JevError, Judgement, SchemaError, load_all, parse_answers,
                             validate_schema)
from urhus_agent.policy import Calibration, decide, kelly_fraction

SCHEMAS = load_all(Path(__file__).resolve().parents[1] / "schemas" / "jev")
SNAP = {"mid": 100.0, "spr_bps": 2.0, "rv15_bps": 8.0}
GOOD_CAL = Calibration(buckets=((0.9, 1.0, 0.62, 500),))


def J(**kw):
    base = dict(regime="trending", regime_conf=0.9, direction="long", direction_conf=0.9,
                direction_prob=0.93, toxic_flow=0.1, setup_quality=2.4, risk_state="safe")
    return Judgement(**{**base, **kw})


def run(j, sym="HYPE", cal=GOOD_CAL, room=1e9, eq=10_000.0):
    return decide(j, SCHEMAS[sym], SNAP, eq, room, PolicyParams(), CostModel(), cal)


def test_eight_finalists_compile_and_validate():
    assert set(SCHEMAS) == {"BTC", "ETH", "HYPE", "PUMP", "SKY", "AAVE", "UNI", "ENA"}
    for s in SCHEMAS.values():
        assert set(s.questions) == {"regime", "direction", "toxic_flow", "setup_quality", "risk_state"}


def test_fires_when_all_gates_pass():
    d = run(J())
    assert d.action == "enter" and d.side == "long" and d.notional > 0


@pytest.mark.parametrize("kw,gate", [
    (dict(setup_quality=1.99), "setup_quality"),
    (dict(direction_conf=0.80), "direction_confidence"),     # must be strictly above 0.80
    (dict(risk_state="near_limit"), "risk_state"),
    (dict(risk_state="reduce"), "risk_state"),
    (dict(direction="neutral"), "neutral"),
    (dict(direction="short"), "side_not_in_thesis"),         # HYPE is long-only
    (dict(toxic_flow=0.7), "toxic_flow"),
])
def test_each_gate_blocks(kw, gate):
    d = run(J(**kw))
    assert d.action == "hold" and gate in d.blocked_by and d.notional == 0


def test_escalates_on_low_confidence_or_crisis():
    assert run(J(direction_conf=0.59)).action == "escalate"
    assert run(J(regime="crisis")).action == "escalate"
    assert run(J(direction_conf=0.60, setup_quality=0)).action == "hold"


def test_cold_start_does_not_trade():
    d = run(J(), cal=Calibration())
    assert d.action == "hold" and "no_edge_after_costs" in d.blocked_by
    assert d.kelly < 1e-9


def test_measured_win_rate_below_breakeven_does_not_trade():
    d = run(J(), cal=Calibration(buckets=((0.9, 1.0, 0.33, 500),)))    # 2:1 payoff needs more than 1/3
    assert d.action == "hold" and "no_edge_after_costs" in d.blocked_by


def test_size_never_exceeds_quarter_kelly_or_risk_room():
    cal = Calibration(buckets=((0.9, 1.0, 0.99, 10_000),))
    j = J(direction_prob=0.999, direction_conf=1.0, setup_quality=3.0)
    d = run(j, cal=cal)
    stop, cost = d.stop_bps, CostModel().round_trip_bps(2.0)
    b = (d.take_bps - cost) / (stop + cost)
    assert d.kelly <= 0.25 * kelly_fraction(0.99, b) + 1e-12
    assert d.kelly <= 0.25
    assert d.notional * (stop + cost) / 1e4 <= 0.25 * 10_000 + 1e-6      # capital at risk
    assert run(j, cal=cal, room=123.0).notional == 123.0


def test_calibration_can_only_lower_the_models_probability():
    cal = Calibration(buckets=((0.9, 1.0, 0.99, 500), (0.5, 0.6, 0.40, 500), (0.6, 0.7, 0.9, 5)))
    assert cal.win_prob(0.93, 0.4) == 0.93      # measured 0.99, capped at the model's own 0.93
    assert cal.win_prob(0.55, 0.4) == 0.40
    assert cal.win_prob(0.65, 0.4) == 0.4       # too few samples: break-even, so Kelly is zero


def test_costs_can_remove_the_edge():
    wide = dict(SNAP, spr_bps=60.0)
    d = decide(J(), SCHEMAS["HYPE"], wide, 10_000.0, 1e9, PolicyParams(), CostModel(), GOOD_CAL)
    assert d.action == "hold" and "no_edge_after_costs" in d.blocked_by


def test_kelly_math():
    assert kelly_fraction(0.6, 1.0) == pytest.approx(0.2)
    assert kelly_fraction(0.5, 1.0) == 0
    assert kelly_fraction(0.4, 1.0) < 0
    assert kelly_fraction(0.9, 0) == 0


RESP = {"model": "jev-1.14.0", "usage": {"input_tokens": 512}, "answers": {
    "regime": {"type": "choice", "choice": "trending", "confidence": 0.8, "probabilities": {"trending": 0.85}},
    "direction": {"type": "choice", "choice": "long", "confidence": 0.85, "probabilities": {"long": 0.9, "short": 0.05, "neutral": 0.05}},
    "toxic_flow": {"type": "noul", "noul": 0.2},
    "setup_quality": {"type": "score", "score": 2.3, "confidence": 0.6, "probabilities": {}},
    "risk_state": {"type": "choice", "choice": "safe", "confidence": 0.9, "probabilities": {"safe": 0.95}}}}


def test_parse_valid_response():
    j = parse_answers(RESP)
    assert (j.direction, j.direction_prob, j.setup_quality, j.input_tokens) == ("long", 0.9, 2.3, 512)


@pytest.mark.parametrize("mutate", [
    lambda r: r["answers"].pop("risk_state"),
    lambda r: r["answers"]["direction"].update(choice="buy_everything"),
    lambda r: r["answers"]["toxic_flow"].update(noul=1.7),
    lambda r: r["answers"]["setup_quality"].update(score=float("nan")),
    lambda r: r["answers"]["direction"].update(confidence="high"),
])
def test_malformed_responses_raise(mutate):
    r = json.loads(json.dumps(RESP))
    mutate(r)
    with pytest.raises(JevError):
        parse_answers(r)


def test_schema_cannot_carry_trading_parameters():
    raw = dict(SCHEMAS["BTC"].raw)
    with pytest.raises(SchemaError):
        validate_schema({**raw, "policy": {"min_direction_confidence": 0.1}})
    with pytest.raises(SchemaError):
        validate_schema({**raw, "max_drawdown": 0.9})
    q = json.loads(json.dumps(raw["questions"]))
    q["direction"]["criteria"]["all_in"] = "x"
    with pytest.raises(SchemaError):
        validate_schema({**raw, "questions": q})
