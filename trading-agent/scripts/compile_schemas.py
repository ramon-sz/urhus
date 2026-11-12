#!/usr/bin/env python3
"""Compile the research finalists into typed Jev decision schemas (schemas/jev/<SYM>.json).

The thesis decides WHICH SIDE a symbol may be traded on (allowed_sides, enforced in code).
Jev only sees the numeric snapshot, so its questions are about what the snapshot shows:
timing and flow, never fundamentals. Field glossary is repeated in each question because
Jev evaluates every question in isolation.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urhus_agent.jev import validate_schema  # noqa: E402

GLOSSARY = (
    "The state is one order-book snapshot. Fields: mid price; spr_bps = bid/ask spread in bps; "
    "imb1 and imb5 = (bid size - ask size)/(sum) at the top 1 and top 5 levels, -1..1, positive "
    "means more resting bids; micro_bps = size-weighted microprice minus mid in bps; "
    "dep10_bid_usd and dep10_ask_usd = resting USD within 10 bps of mid; retN_bps = return over "
    "the last N closed one-minute bars in bps; rv15_bps and rv60_bps = standard deviation of "
    "one-minute returns over 15 and 60 bars in bps; upd_last_bar = book updates in the last bar; "
    "pos_pct_eq = our position as a percent of equity (signed); upnl_bps = unrealised P&L on it; "
    "dd_pct = our drawdown from peak equity in percent; day_pnl_pct = today's P&L in percent. "
    "null means not enough history yet."
)

FINALISTS = {
    "BTC": dict(sides=["long", "short"],
                thesis="Regime anchor. Price is at its 200-day average after a 28% drawdown while stablecoin supply contracts and a December hike is priced. No directional thesis; trade only clear intraday structure in either direction.",
                invalidation=["Not applicable: this is the regime instrument, not a thesis position."]),
    "ETH": dict(sides=["short"],
                thesis="Short bias. Ethereum L1 retained about $6.2M of fees in 30 days against a $248B market cap, and ETH/BTC fell from 0.0336 to 0.0277 in a year. Value accrual to ETH from activity is thin at this price.",
                invalidation=["ETH/BTC closes above its 90-day-ago level (0.0299) for a week", "L1 30-day revenue more than triples from $6.2M", "Stablecoin supply resumes 30-day growth while ETH leads BTC"]),
    "HYPE": dict(sides=["long"],
                 thesis="Long bias. Hyperliquid routed about $68.8M to HYPE holders via buybacks in the last 30 days ($680M over 12 months) against a $16.9B circulating market cap, roughly 20x annualised. Revenue is trading fees, not token incentives.",
                 invalidation=["30-day holders revenue falls below $35M", "Team or foundation unlocks reach the market at materially more than the committed pace", "A venue outage, exploit or regulatory action against the perps venue"]),
    "PUMP": dict(sides=["long"],
                 thesis="Long bias, smallest size. Pump.fun bought back about $21.9M of PUMP in 30 days against a $1.55B market cap, roughly 6x annualised, the cheapest cash-flow multiple screened. The revenue is memecoin launch activity, which is cyclical and falling.",
                 invalidation=["30-day revenue falls below $25M", "The buyback share of revenue is cut again", "Monthly insider unlocks are not absorbed (price makes new lows on unlock weeks)"]),
    "SKY": dict(sides=["long", "short"],
                thesis="Two-sided. Sky earned about $13.2M protocol revenue in 30 days against a $1.34B market cap, but USDS supply fell from $6.96B to $5.37B in a month and buybacks were redirected to reserves. Cheap on revenue, deteriorating on the driver of that revenue.",
                invalidation=["Long side: USDS supply keeps falling for another month", "Short side: USDS supply stabilises above $5.4B and buybacks resume"]),
    "AAVE": dict(sides=["long"],
                 thesis="Long bias. Aave holds $16.3B TVL and earned about $87M protocol revenue over 12 months against a $1.75B market cap, with supply 97% circulating. Holder revenue in the last 30 days reads zero, so accrual currently depends on governance restarting buybacks.",
                 invalidation=["30-day protocol revenue falls below $3.5M", "Governance formally ends or further cuts the buyback budget", "A bad-debt event that draws on the safety module"]),
    "UNI": dict(sides=["long", "short"],
                thesis="Two-sided. The fee switch is live and burned about $8.2M of UNI in 30 days against a $3.7B market cap, roughly 37x annualised. Accrual is real but small relative to price, and v4 sits outside the fee framework.",
                invalidation=["Long side: 30-day burn falls below $5M", "Short side: fees are extended to v4 or more chains and the 30-day burn exceeds $15M"]),
    "ENA": dict(sides=["short"],
                thesis="Short bias. ENA has a $1.9B market cap while the proposed buyback only activates above $7.5B USDe supply and USDe stands near $4.9B. Funding is near neutral, which compresses the basis yield the product depends on.",
                invalidation=["USDe supply exceeds $7.5B and buybacks begin", "Perp funding sustains above 10% annualised for a month", "A fee switch that does not depend on the supply threshold is enacted"]),
}


def questions(sym: str, thesis_side: str) -> dict:
    return {
        "regime": {
            "type": "choice",
            "instructions": f"Which short-term market regime does this {sym} snapshot show? Judge only from the numbers. {GLOSSARY}",
            "criteria": {
                "trending": "Returns over 5, 15 and 60 bars share one sign and the 15-bar return is large relative to rv15_bps",
                "mean_reverting": "Returns over different horizons disagree in sign or are small relative to rv15_bps, with a normal spread",
                "high_vol": "rv15_bps is well above rv60_bps or the spread is several times its usual width, but the book is still two-sided",
                "crisis": "Extreme one-sided move with a very wide spread or almost no resting depth on one side",
            },
        },
        "direction": {
            "type": "choice",
            "instructions": f"Over the next 15 one-minute bars, which way is the {sym} mid price more likely to move by more than the spread? Judge only from the numbers. {GLOSSARY}",
            "criteria": {
                "long": "Recent returns, book imbalance and microprice all lean upward",
                "short": "Recent returns, book imbalance and microprice all lean downward",
                "neutral": "The signals conflict, are weak, or there is not enough history",
            },
        },
        "toxic_flow": {
            "type": "noul",
            "instructions": f"The resting liquidity in this {sym} snapshot is likely to be run over by informed or aggressive flow in the next few bars: the microprice is far from mid, depth is thin on the side the price is moving toward, and update activity is elevated. {GLOSSARY}",
        },
        "setup_quality": {
            "type": "score",
            "instructions": f"How clean is the short-term {thesis_side} entry setup in this {sym} snapshot? Judge only from the numbers. {GLOSSARY}",
            "criteria": [
                "No setup: signals conflict or history is missing",
                "Weak: one signal leans the right way, the others are flat or opposed",
                "Good: returns and book imbalance agree, spread is tight, volatility is ordinary",
                "Excellent: returns across horizons, imbalance at 1 and 5 levels and microprice all agree, with a tight spread and deep book",
            ],
        },
        "risk_state": {
            "type": "choice",
            "instructions": f"How much risk room do the account fields in this {sym} snapshot show? Use pos_pct_eq, upnl_bps, dd_pct and day_pnl_pct. {GLOSSARY}",
            "criteria": {
                "safe": "Drawdown under 5 percent, day P&L better than -1 percent, and position under 10 percent of equity",
                "near_limit": "Drawdown between 5 and 10 percent, or day P&L between -1 and -2 percent, or position above 10 percent of equity",
                "reduce": "Drawdown above 10 percent, or day P&L worse than -2 percent",
            },
        },
    }


def main() -> None:
    out = Path(__file__).resolve().parents[1] / "schemas" / "jev"
    out.mkdir(parents=True, exist_ok=True)
    for sym, f in FINALISTS.items():
        side = "long or short" if len(f["sides"]) == 2 else f["sides"][0]
        doc = {"symbol": sym, "version": 1, "compiled": "2026-11-12", "allowed_sides": f["sides"],
               "thesis": f["thesis"], "invalidation": f["invalidation"], "questions": questions(sym, side)}
        validate_schema(doc)
        (out / f"{sym}.json").write_text(json.dumps(doc, indent=2) + "\n")
        print("wrote", out / f"{sym}.json")


if __name__ == "__main__":
    main()
