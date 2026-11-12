"""Escalation from the reflex (Jev) to the brain (Claude Opus 5.5).

The loop never blocks on the brain. An escalation puts the symbol into stand-down (no new
entries) and is appended to a queue. A brain verdict can only keep the stand-down or lift
it; it cannot place an order, change size, or touch a limit.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Literal

STAND_DOWN_MS = 30 * 60_000          # default hold-off when no verdict arrives


@dataclass
class Escalations:
    queue_path: Path
    reviewer: Callable[[dict], dict] | None = None      # optional synchronous brain call
    _until: dict = field(default_factory=dict)          # symbol -> ts until which entries are off

    def raise_(self, ts: int, symbol: str, why: str, snapshot: dict, judgement: dict, thesis: str) -> None:
        if self.standing_down(symbol, ts):
            return                                   # one escalation per stand-down window
        rec = {"ts": ts, "symbol": symbol, "why": why, "snapshot": snapshot,
               "judgement": judgement, "thesis": thesis}
        self.queue_path.parent.mkdir(parents=True, exist_ok=True)
        with self.queue_path.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        self._until[symbol] = ts + STAND_DOWN_MS
        if self.reviewer is not None:
            try:
                self.apply_verdict(symbol, ts, self.reviewer(rec))
            except Exception:                         # brain failure must never free the symbol
                pass

    def apply_verdict(self, symbol: str, ts: int, verdict: dict) -> None:
        action = verdict.get("action")
        if action == "resume":
            self._until[symbol] = ts
        elif action == "stand_down":
            minutes = min(max(int(verdict.get("minutes", 30)), 1), 24 * 60)
            self._until[symbol] = ts + minutes * 60_000
        # anything else: keep the default stand-down

    def standing_down(self, symbol: str, ts: int) -> bool:
        return ts < self._until.get(symbol, 0)


def opus_reviewer() -> Callable[[dict], dict]:
    """Builds a reviewer that asks Claude Opus 5.5 for a deep re-read.

    Requires the optional ``brain`` extra (anthropic, pydantic) and Anthropic credentials.
    """
    import anthropic
    from pydantic import BaseModel

    class BrainVerdict(BaseModel):
        action: Literal["resume", "stand_down"]
        minutes: int
        thesis_invalidated: bool
        rationale: str

    client = anthropic.Anthropic()
    system = (
        "You are the slow, careful layer of a trading system. A fast model flagged a market "
        "state it could not judge confidently, or judged to be a crisis. Decide only whether "
        "new entries in this symbol should stay off, and for how long. You cannot place orders "
        "or change sizes or limits; code owns those. Prefer standing down when the evidence is "
        "thin. Say whether the thesis invalidation conditions appear to be met."
    )

    def review(rec: dict) -> dict:
        resp = client.messages.parse(
            model="claude-opus-5-5",
            max_tokens=16000,
            thinking={"type": "adaptive"},
            output_config={"effort": "high"},
            system=system,
            messages=[{"role": "user", "content": json.dumps(rec)}],
            output_format=BrainVerdict,
        )
        if resp.stop_reason == "refusal" or resp.parsed_output is None:
            return {"action": "stand_down", "minutes": 30}
        return resp.parsed_output.model_dump()

    return review
