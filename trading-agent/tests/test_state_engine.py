import copy

import pytest

from urhus_agent.state_engine import (CausalityError, MAX_SNAPSHOT_CHARS, StateEngine, encode,
                                      estimate_tokens)
from conftest import make_book, stream


def feed(eng, evs):
    for e in evs:
        eng.on_book(e)
    return eng


def test_snapshot_is_under_400_tokens_even_with_extreme_values(books):
    eng = feed(StateEngine("PUMP"), books)
    eng.on_account(eng.now, -123456789.123456, 0.00338791, 98765432.1)
    snap = eng.snapshot(eng.now)
    assert len(encode(snap)) <= MAX_SNAPSHOT_CHARS
    assert estimate_tokens(snap) < 400


def test_future_events_cannot_change_a_past_snapshot(books):
    cut = len(books) // 2
    a = feed(StateEngine("BTC"), books[:cut])
    t = a.now
    snap_then = a.snapshot(t)
    b = feed(StateEngine("BTC"), books[:cut])
    frozen = copy.deepcopy(b)
    feed(b, books[cut:])                       # the future arrives on b only
    assert frozen.snapshot(t) == snap_then     # prefix determinism
    with pytest.raises(CausalityError):
        b.snapshot(t)                          # and the advanced engine refuses to answer for the past


def test_out_of_order_event_is_dropped_not_applied(books):
    eng = feed(StateEngine("BTC"), books)
    before = eng.snapshot(eng.now)
    late = make_book(eng.now - 5_000, 1.0)     # absurd price with an old timestamp
    assert eng.on_book(late) is False
    assert eng.stale_dropped == 1
    assert eng.snapshot(eng.now) == before


def test_bar_stats_use_closed_bars_only():
    evs = stream(n_bars=30, per_bar=1, vol_bps=0.0)
    eng = feed(StateEngine("BTC"), evs)
    r1 = eng.snapshot(eng.now)["ret1_bps"]
    spike = make_book(eng.now + 1_000, 200.0)  # same forming bar, price doubles
    eng.on_book(spike)
    snap = eng.snapshot(eng.now)
    assert snap["mid"] == pytest.approx(200.0)
    assert snap["ret1_bps"] == r1              # the forming bar does not leak into returns


def test_core_fields_are_computed_correctly():
    eng = StateEngine("X")
    eng.on_book(make_book(60_000, 100.0, spread_bps=10.0, bid_sz=3.0, ask_sz=1.0))
    eng.on_account(60_000, 2.0, 95.0, 1000.0)
    eng.on_account(60_001, 2.0, 95.0, 900.0)
    s = eng.snapshot(60_001)
    assert s["mid"] == pytest.approx(100.0)
    assert s["spr_bps"] == pytest.approx(10.0)
    assert s["imb1"] == pytest.approx(0.5)
    assert s["micro_bps"] == pytest.approx(2.5)          # microprice leans to the ask when bids are larger
    assert s["pos_pct_eq"] == pytest.approx(200 / 900 * 100, abs=0.01)
    assert s["dd_pct"] == pytest.approx(10.0)
    assert s["upnl_bps"] == pytest.approx((100 / 95 - 1) * 1e4, abs=0.1)
    assert s["age_ms"] == 1
    assert s["ret1_bps"] is None                         # no closed bars yet


def test_crossed_book_is_rejected():
    eng = StateEngine("X")
    bad = make_book(1_000, 100.0, spread_bps=-5.0)
    assert eng.on_book(bad) is False
