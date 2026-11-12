"""Jev schema loading, the HTTP client, and typed parsing of answers.

Request/response shape follows docs.typesafe.ai (read 2026-11-12):
  POST https://api.typesafe.ai/v1/systemone   Authorization: Bearer $TYPESAFE_API_KEY
  body: {"model", "state", "questions": {id: {"type": choice|score|noul, "instructions", "criteria"}}}
  answers: choice -> choice/confidence/probabilities; score -> score/confidence/probabilities; noul -> noul

Note from the Jev docs: ``confidence`` measures how concentrated the probability
distribution is. It is NOT the probability that the answer is right, and neither number
is the probability that a trade wins. Sizing therefore goes through a calibration map
fitted on our own resolved outcomes (see policy.py / review.py).
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

API_URL = "https://api.typesafe.ai/v1/systemone"
REGIMES = ("trending", "mean_reverting", "high_vol", "crisis")
DIRECTIONS = ("long", "short", "neutral")
RISK_STATES = ("safe", "near_limit", "reduce")
REQUIRED = {"regime": "choice", "direction": "choice", "toxic_flow": "noul",
            "setup_quality": "score", "risk_state": "choice"}


class SchemaError(ValueError):
    pass


class JevError(RuntimeError):
    pass


@dataclass(frozen=True)
class Schema:
    symbol: str
    version: int
    allowed_sides: tuple[str, ...]
    thesis: str
    invalidation: tuple[str, ...]
    questions: dict
    raw: dict


def validate_schema(d: dict) -> Schema:
    for k in ("symbol", "version", "allowed_sides", "thesis", "invalidation", "questions"):
        if k not in d:
            raise SchemaError(f"missing field {k!r}")
    q = d["questions"]
    if set(q) != set(REQUIRED):
        raise SchemaError(f"questions must be exactly {sorted(REQUIRED)}, got {sorted(q)}")
    for name, typ in REQUIRED.items():
        if q[name].get("type") != typ:
            raise SchemaError(f"{name} must be type {typ}")
        if not q[name].get("instructions"):
            raise SchemaError(f"{name} needs instructions")
    for name, opts in (("regime", REGIMES), ("direction", DIRECTIONS), ("risk_state", RISK_STATES)):
        if tuple(q[name].get("criteria", {})) != opts:
            raise SchemaError(f"{name} criteria must be exactly {opts} in that order")
    if len(q["setup_quality"].get("criteria", [])) != 4:
        raise SchemaError("setup_quality needs 4 rubric levels (score 0..3)")
    sides = tuple(d["allowed_sides"])
    if not sides or any(s not in ("long", "short") for s in sides):
        raise SchemaError("allowed_sides must be a non-empty subset of long/short")
    # A schema is judgement text only. Numbers that gate or size trades live in code.
    forbidden = {"policy", "limits", "risk", "size", "kelly", "max_drawdown", "thresholds"}
    if forbidden & set(d):
        raise SchemaError(f"schema may not carry trading parameters: {sorted(forbidden & set(d))}")
    return Schema(d["symbol"], int(d["version"]), sides, d["thesis"], tuple(d["invalidation"]), q, d)


def load_schema(path: str | Path) -> Schema:
    return validate_schema(json.loads(Path(path).read_text()))


def load_all(directory: str | Path) -> dict[str, Schema]:
    out = {}
    for p in sorted(Path(directory).glob("*.json")):
        s = load_schema(p)
        out[s.symbol] = s
    return out


@dataclass(frozen=True)
class Judgement:
    regime: str
    regime_conf: float
    direction: str
    direction_conf: float
    direction_prob: float          # probability mass on the chosen direction
    toxic_flow: float
    setup_quality: float
    risk_state: str
    model: str = ""
    input_tokens: int = 0
    latency_ms: float = 0.0

    def to_dict(self) -> dict:
        return dict(self.__dict__)


def parse_answers(resp: dict) -> Judgement:
    """Strict parse. Anything unexpected raises, and the caller treats that as HOLD."""
    try:
        a = resp["answers"]
        reg, dr, rs = a["regime"], a["direction"], a["risk_state"]
        if reg["choice"] not in REGIMES or dr["choice"] not in DIRECTIONS or rs["choice"] not in RISK_STATES:
            raise JevError("choice outside the declared options")
        j = Judgement(
            regime=reg["choice"], regime_conf=float(reg["confidence"]),
            direction=dr["choice"], direction_conf=float(dr["confidence"]),
            direction_prob=float(dr["probabilities"][dr["choice"]]),
            toxic_flow=float(a["toxic_flow"]["noul"]),
            setup_quality=float(a["setup_quality"]["score"]),
            risk_state=rs["choice"],
            model=str(resp.get("model", "")),
            input_tokens=int(resp.get("usage", {}).get("input_tokens", 0)),
        )
    except (KeyError, TypeError, ValueError) as e:
        raise JevError(f"malformed Jev response: {e!r}") from e
    for name, lo, hi in (("regime_conf", 0, 1), ("direction_conf", 0, 1), ("direction_prob", 0, 1),
                         ("toxic_flow", 0, 1), ("setup_quality", 0, 3)):
        v = getattr(j, name)
        if not (lo <= v <= hi):          # also rejects NaN
            raise JevError(f"{name}={v} out of range")
    return j


class Judge(Protocol):
    def judge(self, schema: Schema, snapshot: dict) -> Judgement: ...


class JevClient:
    """Thin stdlib client. One call per symbol per bar; all five questions in one request."""

    def __init__(self, api_key: str | None = None, model: str = "jev-latest",
                 timeout_s: float = 2.0, retries: int = 2):
        self.api_key = api_key or os.environ.get("TYPESAFE_API_KEY", "")
        if not self.api_key:
            raise JevError("TYPESAFE_API_KEY is not set")
        self.model, self.timeout_s, self.retries = model, timeout_s, retries

    def judge(self, schema: Schema, snapshot: dict) -> Judgement:
        body = json.dumps({"model": self.model, "state": snapshot,
                           "questions": schema.questions}, allow_nan=False).encode()
        last: Exception | None = None
        for attempt in range(self.retries + 1):
            req = urllib.request.Request(API_URL, data=body, method="POST", headers={
                "Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"})
            t0 = time.perf_counter()
            try:
                with urllib.request.urlopen(req, timeout=self.timeout_s) as r:
                    j = parse_answers(json.loads(r.read()))
                return Judgement(**{**j.to_dict(), "latency_ms": (time.perf_counter() - t0) * 1e3})
            except urllib.error.HTTPError as e:
                last = e
                if e.code not in (429, 529, 500, 502, 503):
                    raise JevError(f"Jev HTTP {e.code}") from e
            except (urllib.error.URLError, TimeoutError) as e:
                last = e
            time.sleep(0.2 * 2 ** attempt)
        raise JevError(f"Jev unavailable after retries: {last!r}")


class DryRunJudge:
    """Deterministic stand-in used ONLY for tests and plumbing dry-runs without an API key.

    It is a fixed rule on snapshot fields, not a model and not a trading signal. Its
    outputs say nothing about how Jev will answer, and no result produced with it is
    evidence of edge.
    """

    def judge(self, schema: Schema, snapshot: dict) -> Judgement:
        rv = snapshot.get("rv15_bps") or 0.0
        r15 = snapshot.get("ret15_bps") or 0.0
        imb = snapshot.get("imb5") or 0.0
        z = r15 / (rv * 15 ** 0.5) if rv else 0.0
        regime = "crisis" if rv > 60 else "high_vol" if rv > 25 else "trending" if abs(z) > 1 else "mean_reverting"
        direction = "long" if z > 0.5 and imb > 0 else "short" if z < -0.5 and imb < 0 else "neutral"
        p = min(0.95, 0.5 + 0.2 * abs(z) + 0.2 * abs(imb)) if direction != "neutral" else 0.6
        return Judgement(regime, 0.7, direction, (3 * p - 1) / 2, p,
                         toxic_flow=min(1.0, abs(snapshot.get("micro_bps") or 0.0) / 5),
                         setup_quality=min(3.0, abs(z) + abs(imb) * 2),
                         risk_state="safe" if (snapshot.get("dd_pct") or 0) < 10 else "reduce",
                         model="dry-run-stub")
