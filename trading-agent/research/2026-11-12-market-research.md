# Market research and finalists — 12 November 2026

**How to read this.** Numbers marked **[P]** were pulled directly from a primary API at about
12:20 UTC on 2026-11-12 (CoinGecko, DefiLlama, Hyperliquid) and can be re-pulled with the
endpoints in the Sources section. Numbers marked **[S]** come from secondary reporting found by
web search and were not verified against the primary record. Anything marked **[E]** is my own
arithmetic on [P] numbers; anything marked **[SPEC]** is speculation. Multiples use 30-day
revenue × 12.17 and are a snapshot, not a forecast. Nothing here is investment advice.

## 1. Regime

| Input | Reading | Tag |
|---|---|---|
| BTC | $73,022; 50-day avg $80,914; 200-day avg $73,097; −28% from the 1-year high of $101,634; −12% in 30 days; 30-day realised vol 34% annualised | [P]/[E] |
| ETH | $2,026; below both its 50-day ($2,430) and 200-day ($2,149) averages; −41% from 1-year high; −19% in 30 days | [P]/[E] |
| ETH/BTC | 0.0277, from 0.0299 ninety days ago and 0.0336 a year ago | [E] |
| Dominance | BTC 60.5%, ETH 10.2%; total market cap $2.42T, −4.9% in 24h | [P] |
| Stablecoins | $289.1B; −1.5% in 7 days, −4.9% (−$14.9B) in 30 days; all-time high was $312.9B. USDT $184.0B → $175.7B and USDC $72.9B → $69.7B over the month | [P] |
| Funding (Hyperliquid, hourly, annualised) | BTC +11%, ETH +1.7%, SOL +4.5%; negative on UNI (−20%), LINK (−17%), PUMP (−15%), JUP (−57%) | [P]/[E] |
| Open interest (Hyperliquid only) | $8.41B total; BTC $2.93B, ETH $1.57B, HYPE $1.51B | [P] |
| Cross-venue OI and liquidations | about $127B futures OI; about $710M liquidated on the CPI day | [S] |
| On-chain fees | all protocols $2.18B in 30 days, −16% month on month; revenue paid to token holders −49% month on month | [P] |
| Macro | Fed funds 3.75–4.00%; a 25bp **hike** on 9 December priced at roughly 77–86% | [S] |
| Flows | five straight sessions of US spot BTC ETF outflows; negative Coinbase premium | [S] |

**Call: risk-off drawdown with contracting liquidity.** BTC is sitting on its 200-day average
with leverage already reduced (funding near neutral), dollars leaving the system (stablecoin
supply shrinking at the fastest 30-day pace since 2022 per [S]), and a rate hike priced.
In the schema's vocabulary the daily regime is `high_vol` leaning `trending` down, not `crisis`.
Narrative rotation is toward the few tokens with cash flow to holders and away from governance
tokens with none; holder revenue across DeFi halved in a month, so even that group is shrinking.

Implication for the agent: long theses get traded small and only on clean intraday structure;
short theses are allowed; BTC losing the 200-day average decisively would be the cue to re-run
this research before taking any new long.

## 2. Finalists

Screen: tokens where market cap looks disconnected from revenue that reaches the token, in
either direction. Supply, revenue and TVL are [P]; unlock and governance facts are [S].

### HYPE — long bias
- **Numbers.** $70.67; market cap $16.9B; FDV $67.3B; 239M of 952M supply circulating (25%).
  Fees $89.6M / 30d; revenue to holders (buybacks) $68.8M / 30d and $680M / 12 months.
  Market cap ≈ 20× annualised holder revenue [E]. Funding +11% annualised, OI $1.5B.
- **Thesis.** The largest fee stream in the screen, almost all routed to buying the token, and
  earned from trading activity rather than emissions.
- **Catalysts.** Confirmed: ongoing Assistance Fund buybacks [P via DefiLlama]. Speculative:
  formal burn of fund holdings, new product lines (outcomes markets earned $0.14M / 30d, so not
  yet material).
- **Bear case.** FDV is 4× market cap. The team allocation vests into 2027–28; the 6 November
  release was reported as 180k HYPE against 9.9M scheduled on paper [S], so supply discipline is
  a choice that can change. Buybacks are pro-cyclical: reported $255M in Q4 2025 and $192M in
  Q1 2026 [S], and fees fall with volumes in exactly this regime. Perp-venue competition and
  regulatory exposure are structural.
- **Invalidation.** 30-day holder revenue below $35M; unlocks reaching the market well above the
  committed pace; venue outage, exploit, or enforcement action.

### PUMP — long bias, smallest size
- **Numbers.** $0.00339; market cap $1.55B; FDV $2.79B; 458B of 823B total supply circulating (max 1T). Fees
  $136M / 30d; revenue $49.1M; buybacks $21.9M / 30d ($293M / 12 months). ≈ 5.8× annualised
  buybacks, 2.6× revenue [E]. Funding −15% annualised (shorts pay to hold).
- **Thesis.** Cheapest cash-flow multiple found, with crowded short positioning.
- **Catalysts.** Confirmed: 50% of net revenue to buyback-and-burn since April 2026 [S, The
  Block/CoinDesk]. Speculative: a memecoin-activity rebound.
- **Bear case.** The multiple is low because the market expects revenue to keep falling: it is
  memecoin launch volume, the most cyclical revenue in crypto. The buyback share was already
  halved once. About 6.9B tokens unlock monthly through July 2029 and roughly 240B community
  tokens have no published schedule [S]. Earlier buybacks did not support the price.
- **Invalidation.** 30-day revenue below $25M; another cut to the buyback share; new lows on
  unlock weeks.

### SKY — two-sided
- **Numbers.** $0.0571; market cap $1.34B; supply fully circulating. Sky Lending fees
  $27.5M / 30d, protocol revenue $13.2M, to holders $5.5M; 12-month revenue $190M. ≈ 8× revenue,
  20× holder revenue [E]. USDS supply $6.96B → $5.37B in a month (−23%) [P].
- **Thesis.** Cheap on trailing revenue with no unlock overhang, but the stablecoin that
  produces the revenue is shrinking fast, so the trailing multiple overstates forward earnings.
- **Catalysts.** Confirmed: none near-term. Speculative: buybacks resuming once the $150M
  reserve target is met [S].
- **Bear case.** Net surplus was redirected from buybacks to reserves [S]; revenue follows USDS
  supply down; SKY ADV is about $7M [P], so slippage is material.
- **Invalidation.** Long: another month of USDS decline. Short: USDS stabilises above $5.4B and
  buybacks resume.

### AAVE — long bias
- **Numbers.** $113.4; market cap $1.75B; 97% circulating; TVL $16.3B (largest in DeFi lending).
  Fees $39.6M / 30d; protocol revenue $5.3M / 30d and $87M / 12 months; revenue to holders
  **$0 in the last 30 days**, $18.5M over 12 months. ≈ 27× on the last 30 days, 20× trailing [E].
  −47% in a year.
- **Thesis.** Franchise value (deposits, brand, no dilution) priced as if buybacks never return.
- **Catalysts.** Speculative, not confirmed: reports conflict on whether automated buybacks
  under "Aavenomics 3.0" are live [S]; the 30-day [P] figure says nothing reached holders.
- **Bear case.** Revenue is down with borrow demand; the buyback budget was cut from $50M to
  $30M and then paused after the rsETH incident [S]; value accrual depends on a governance vote,
  which is exactly the weak form of accrual this screen is meant to penalise.
- **Invalidation.** 30-day protocol revenue below $3.5M; buybacks formally ended; a bad-debt
  event drawing on the safety module.

### UNI — two-sided
- **Numbers.** $6.08; market cap $3.70B; FDV $5.39B. Fees $76.2M / 30d; burned for holders
  $8.2M / 30d ($64M / 12 months). ≈ 37× [E]. Funding −20% annualised.
- **Thesis.** Accrual finally exists, but is small against price; the trade is whichever way the
  burn rate breaks.
- **Catalysts.** Confirmed: fee switch live with a 100M UNI burn executed [S, The Block/
  Cointelegraph]. Speculative: extending fees to v4 and more chains.
- **Bear case.** v4 is outside the fee framework and the burn pace was slowing mid-year [S];
  LPs paying the fee can migrate.
- **Invalidation.** Long: 30-day burn below $5M. Short: fees extended and burn above $15M.

### ENA — short bias
- **Numbers.** $0.141; market cap $1.90B. Fees $17.2M / 30d; protocol revenue $0.06M;
  to holders $0. USDe supply $4.89B [P].
- **Thesis.** A $1.9B token whose proposed buyback only switches on above $7.5B USDe supply [S],
  with supply at $4.9B and funding (the product's yield source) near neutral.
- **Catalysts.** Confirmed: none. Speculative: USDe regrowth.
- **Bear case (against the short).** USDe grew 7% in the last week [P]; the final investor
  unlock was scheduled for 5 October [S], removing a known seller; shorts are crowded after a
  −57% year; a funding spike rebuilds the product quickly.
- **Invalidation.** USDe above $7.5B; funding above 10% annualised for a month; a fee switch
  without the supply threshold.

### ETH — short bias
- **Numbers.** $2,026; market cap $248B. L1 fees $20.0M / 30d, of which $6.2M retained.
- **Thesis.** Activity is not reaching the asset at this valuation and ETH/BTC is in a
  year-long downtrend. Expressed as a short bias on weak structure, not a valuation short.
- **Bear case (against the short).** ETH is a monetary and collateral asset, not a cash-flow
  one, so a fee multiple may be the wrong lens; it is already −41% from its high; staking and
  ETF demand are not captured here.
- **Invalidation.** ETH/BTC above 0.0299 for a week; L1 revenue tripling; stablecoin growth
  resuming with ETH leading.

### BTC — regime anchor, both sides
No valuation thesis. It is the most liquid book, sets the regime for everything above, and is
where the agent's calibration data will accumulate fastest.

## 3. What was screened out
JUP (≈45× holder revenue, −57% funding), PENDLE (revenue collapsed to $0.5M / 30d), LDO and
JTO (near-zero holder revenue), MORPHO (no revenue reaching the token), CRV, CAKE, RAY, LIT
(cheap on paper but small, illiquid, or emission-heavy). AERO was dropped because the
market-cap figure returned by the API looked inconsistent with its supply and I could not
reconcile it.

## 4. Final check
- **Organic or incentive-driven?** HYPE, PUMP and UNI revenue is fee-based. SKY and AAVE
  revenue is interest spread. None of the long theses rests on emissions.
- **Already priced?** Probably yes for the buybacks themselves; they are public. The setups are
  bets that the market over-extrapolates the current revenue decline (longs) or under-prices the
  absence of accrual (shorts). That is a weaker claim than "undiscovered".
- **Does value reach the token?** Directly for HYPE, PUMP, UNI. Partly and discretionarily for
  SKY. Currently not for AAVE and ENA.
- **Costs.** Assumed 4.5 bps taker fee + 2 bps slippage per side plus the spread; the policy
  refuses any trade whose calibrated edge does not clear that. SKY and PUMP need measured
  slippage before any size.
- **Hard limits in code?** Yes; see `src/urhus_agent/risk.py` and the tests that try to
  override them.

## Sources
Primary, pulled 2026-11-12 ~12:20 UTC:
- CoinGecko API: `/api/v3/global`, `/api/v3/coins/markets`, `/api/v3/coins/{bitcoin,ethereum}/market_chart?days=365`
- DefiLlama API: `api.llama.fi/overview/fees?dataType={dailyFees,dailyRevenue,dailyHoldersRevenue}`, `api.llama.fi/protocols`, `stablecoins.llama.fi/stablecoincharts/all`, `stablecoins.llama.fi/stablecoins`
- Hyperliquid API: `api.hyperliquid.xyz/info` (`metaAndAssetCtxs`, `l2Book`)

Secondary, found by web search on 2026-11-12 (dates as given by the source):
- Regime: [Crypto.com Research market pulse, 9 Nov 2026](https://cryptocomresearch.substack.com/p/crypto-market-pulse-2026-11-09); [TokenPost on the $14.2B stablecoin contraction](https://www.tokenpost.com/news/insights/55341); [Au79 Macro Research, 11 Nov 2026](https://martyau79.substack.com/p/11nov2026-crypto-and-macro-liquidity); [The Crypto Desk, 12 Nov 2026](https://thecryptodesk.substack.com/p/the-crypto-desk-thursday-12-november); [Fortune ETH price, 12 Nov 2026](https://fortune.com/article/price-of-ethereum-11-12-2026)
- Macro: [Kalshi Fed rate odds](https://kalshi.com/fed-rate-odds); [Finimize on December hike odds](https://finimize.com/content/wall-street-looked-past-a-fed-pause-and-back-to-december)
- HYPE: [Tokenomist on the unlock gap](https://www.tokenomist.ai/research/hype-tokenomics-330k-or-9-9m-hype-unlocks); [CryptoTicker on the 6 Nov 180k release](https://cryptoticker.io/en/hyperliquid-team-unlock-180000-hype/); [Cointelegraph on the unlock overhang](https://cointelegraph.com/news/maelstrom-warns-hype-token-pressure-11-9b-unlocks)
- PUMP: [The Block, 28 Apr 2026](https://www.theblock.co/post/399288/pump-fun-burns-370-million-pump); [CoinDesk, 29 Apr 2026](https://www.coindesk.com/markets/2026/04/29/pump-fun-burns-36-of-pump-supply-in-usd370-million-wipe-locks-50-revenue-into-ongoing-buybacks); [4Pillars on unlocks](https://research.4pillars.io/en/data/content/pump-insiders-kept-92-of-the-july-unlock)
- AAVE: [governance: pause buybacks](https://governance.aave.com/t/arfc-pause-aave-buybacks/24686); [governance: budget adjustment](https://governance.aave.com/t/arfc-buyback-program-budget-adjustment/24229); [The Defiant on Aavenomics 3.0](https://thedefiant.io/news/defi/aave-confirms-aavenomics-3-0-live-buybacks-dao-spending-cut)
- SKY: [DL News on buybacks redirected to reserves](https://dlnews.com/articles/defi/sky-slashes-buybacks-to-boost-reserves-of-usds-stablecoin/); [Sky ecosystem April update](https://insights.skyeco.com/insights/sky-ecosystem-april-financial-operational-update)
- UNI: [The Block on UNIfication](https://www.theblock.co/post/383742/uniswap-passes-unification-proposal); [Cointelegraph on the 100M burn](https://cointelegraph.com/news/uniswap-executes-100m-uni-burn-after-fee-switch-approval)
- ENA: [The Block, 27 Aug 2026](https://theblock.co/news/ecosystems/2026-08-27-ethena-foundation-proposes-fee-switch-ena-token-buybacks-other-updates-412951); [Tokenomist unlock digest](https://tokenomist.ai/research/weekly-unlock-digest-aug-31-sep-6-2026-ethenas-fee-switch-2)
- Tools: [TypeSafe docs](https://docs.typesafe.ai/introduction/quickstart); [AgenKit](https://agenkit.xyz)
