import math
import random

import pytest

from urhus_agent.state_engine import BookEvent


def make_book(ts, mid, spread_bps=2.0, bid_sz=5.0, ask_sz=5.0, levels=10):
    h = mid * spread_bps / 2e4
    step = mid * 1e-4
    bids = tuple((mid - h - i * step, bid_sz) for i in range(levels))
    asks = tuple((mid + h + i * step, ask_sz) for i in range(levels))
    return BookEvent(ts, bids, asks)


def stream(n_bars=80, start=1_700_000_040_000, mid=100.0, drift_bps=0.0, vol_bps=5.0, seed=1, per_bar=3):
    rnd = random.Random(seed)
    out, ts = [], start
    for _ in range(n_bars):
        for _ in range(per_bar):
            mid *= math.exp((drift_bps / per_bar + rnd.gauss(0, vol_bps / per_bar ** 0.5)) / 1e4)
            out.append(make_book(ts, mid))
            ts += 60_000 // per_bar
    return out


@pytest.fixture
def books():
    return stream()
