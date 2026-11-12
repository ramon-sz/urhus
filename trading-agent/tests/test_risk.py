from urhus_agent.config import HardLimits
from urhus_agent.risk import Account, Order, RiskLayer

T0 = 1_700_000_000_000


def layer(tmp_path):
    return RiskLayer(HardLimits(), tmp_path / "KILL")


def acct(eq=10_000.0, pos=None, px=100.0):
    pos = pos or {}
    return Account(eq, pos, {s: px for s in pos} | {"X": px})


def buy(qty, ts=T0, **kw):
    return Order("X", "buy", qty, ts, 100.0, **kw)


def test_normal_order_passes(tmp_path):
    assert layer(tmp_path).check(buy(5), acct(), 2.0, 100).ok


def test_drawdown_15pct_latches_kill_switch_and_survives_restart(tmp_path):
    r = layer(tmp_path)
    r.mark(T0, 10_000)
    r.mark(T0 + 1, 8_500)                       # exactly 15% off the peak
    assert r.killed()
    v = r.check(buy(1, T0 + 2), acct(8_500), 2.0, 100)
    assert not v.ok and "kill" in v.reason
    fresh = layer(tmp_path)                     # new process, same latch file
    assert not fresh.check(buy(1, T0 + 3), acct(20_000), 2.0, 100).ok


def test_kill_switch_still_allows_reducing(tmp_path):
    r = layer(tmp_path)
    r.arm_kill("manual", T0)
    sell = Order("X", "sell", 5, T0, 100.0, reduce_only=True)
    assert r.check(sell, acct(pos={"X": 5.0}), 2.0, 100).ok
    flip = Order("X", "sell", 9, T0, 100.0)
    assert not r.check(flip, acct(pos={"X": 5.0}), 2.0, 100).ok   # through zero is not a reduction


def test_daily_loss_halts_until_next_utc_day(tmp_path):
    r = layer(tmp_path)
    day0 = (T0 // 86_400_000) * 86_400_000
    r.mark(day0 + 1, 10_000)
    r.mark(day0 + 2, 9_690)                     # -3.1% on the day
    assert not r.killed()
    assert not r.check(buy(1, day0 + 3), acct(9_690), 2.0, 100).ok
    assert r.check(buy(1, day0 + 86_400_000 + 5), acct(9_690), 2.0, 100).ok


def test_position_order_and_gross_caps(tmp_path):
    r = layer(tmp_path)
    assert not r.check(buy(11), acct(), 2.0, 100).ok                         # 11% > 10% order cap
    assert not r.check(buy(6), acct(pos={"X": 15.0}), 2.0, 100).ok           # 21% > 20% position cap
    big = Account(10_000.0, {"A": 20.0, "B": 20.0, "C": 15.0}, {"A": 100.0, "B": 100.0, "C": 100.0, "X": 100.0})
    assert not r.check(buy(6), big, 2.0, 100).ok                             # 61% > 60% gross cap
    assert r.max_addable_notional("X", big) == 500.0


def test_stale_book_wide_spread_and_bad_orders(tmp_path):
    r = layer(tmp_path)
    assert not r.check(buy(1), acct(), 2.0, 6_000).ok
    assert not r.check(buy(1), acct(), 30.0, 100).ok
    assert not r.check(buy(0), acct(), 2.0, 100).ok
    assert not r.check(buy(1), acct(eq=0.0), 2.0, 100).ok
    assert not r.check(Order("X", "sell", 1, T0, 100.0, reduce_only=True), acct(), 2.0, 100).ok


def test_order_rate_limit(tmp_path):
    r = layer(tmp_path)
    for i in range(30):
        assert r.check(buy(0.1, T0 + i), acct(), 2.0, 100).ok
    assert not r.check(buy(0.1, T0 + 31), acct(), 2.0, 100).ok
    assert r.check(buy(0.1, T0 + 3_600_001 + 31), acct(), 2.0, 100).ok
