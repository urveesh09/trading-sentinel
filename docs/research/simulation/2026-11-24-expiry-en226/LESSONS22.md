# Round 22 lessons: EN226–EN240

**Basis:** NIFTY, modelled, after fees, adverse fills, independent sessions unless marked.

**Result:**
- Frozen at `f3b7d17a` and scored once.
- 85 money cells and 254 configurations, giving 762 ledgers.
- **Zero development leads.** EN236 and EN237 are NOT_TESTABLE: no recorded quote packets exist on scored sessions.

All history was already studied, so nothing here is out-of-sample.

## The plain answer

**No new entry signal makes money on NIFTY expiry afternoons** once fills and fees are realistic. These signals trade far more often than the parent: 50–370 campaigns against its 37. The extra trades are mostly losers.

The parent's own book stays the best in history (P21 +₹58,691). It still loses every one of its seven NIFTY 2026 campaigns.

## Why inactivity is not the main problem (EN226)

- The parent issues a direction on 48 of 197 expiries.
- Widening affordability adds few campaigns. Nearest-ATM picks add 16 at a ₹2,500 cap (37 → 53), and those extra trades lose.
- Nearest-ATM is below the original premium-band pick at every cap:

  | Cap | Nearest-ATM | Original |
  |---|---:|---:|
  | ₹1,250 | +₹14.6k | +₹22.6k |
  | ₹2,500 | +₹30.8k | +₹49.6k |
  | ₹5,000 | +₹58.7k | +₹99.2k |

- **A ₹5,000 cap doubles the independent result (+₹99,173), but only by scaling the same winners and losers:**
  - 28 Mar 2024 alone is +₹73,330;
  - 2026 is −₹11,362;
  - the one-lot versions make about ₹13k.
- The continuous ₹5,000 book hit the legacy permanent ₹4,000-drawdown halt on **18 Jan 2024**, before that winner. It ends at −₹543.

## New entries (fixed exit template, no adds)

| Family (central cell) | NIFTY net | Campaigns (won) | Same bars, other side / control | 2026 |
|---|---:|---|---|---:|
| EN227 impulse onset (h3, k0.25) | **−43,016** | 318 (27%) | opposite side −15,473; random side −33,731; matched momentum −38,091 | −14,206 |
| EN228 accepted breakout (1 close, 1 noise) | −41,423 | 232 (28%) | first crossing −72,362; same delay −67,103 | −592 |
| EN229 failed-move reversal (3 noise, 1 confirm) | −4,188 | 24 (25%) | too rare: below support | −5,386 |
| EN230 swing on rotating days (θ2, midpoint) | −8,529 | 137 (46%) | without cost gate −32,013; all events −45,888 | −4,235 |
| EN232 contract ranking (on EN227 entries) | −52,948 to −101,693 | 327–373 | below the original pick in all 6 cells | — |

What this teaches:

1. **One-minute impulses fade.** Buying in the impulse direction loses ₹26.6k before fees. Buying the opposite side breaks even before fees (+₹708), and fees take ₹16.2k. Neither direction pays.
2. **Acceptance helps a little but not enough.**
   - Waiting for a close beyond the level beats buying the first crossing by ₹31k.
   - It also beats simply waiting the same time by ₹26k.
   - It is still −₹41k.
3. **The swing cost gate and range rules remove most of the damage, but not all.** −₹8.5k against −₹45.9k for every event.
4. **Fees and spreads decide these books.**
   - At 1–2 trades a day, fees alone run ₹7k–20k over four years.
   - The parent trades rarely, so it pays about ₹2k in fees.

## Learned and management families

- **EN233 (payoff forecast).**
  - The 3- and 6-minute models almost always choose **cash** (0–1 trades in 137 test sessions).
  - The 12-minute models trade 15–25 times and lose.
  - "Cash is best" is a substantive finding: these eight features carry no payoff information after costs.
  - Trading every candidate instead loses ₹36–44k.
- **EN234 (hold-value model).**
  - +₹1.9k to +₹2.1k over the template exit on the same entries.
  - It is indistinguishable from its unconditional-mean control.
  - All its books are still around −₹35k, because the entries are the problem.
- **EN235 (context-sized adds).** ₹111–9,263 *below* flat P21 adds. Sizing adds by recent path persistence buys less on the slow winners.
- **EN231 (OI filter).**
  - Trading only when put/call OI *opposes* the trade removes losers: +₹21k to +₹23k against all episodes.
  - It still loses (−₹13.8k to −₹15.6k) and is inconsistent by year (2024 −9.2k, 2025 +5.8k, 2026 −10.4k).
  - SENSEX has no OI.

## Combinations

- **EN238 (second stream).** Adding an unfiltered impulse stream to P21 in one wallet costs ₹35k–102k on NIFTY. The new trades take slots and capital from the parent's winners.
  - It helps on SENSEX (+₹14k paired, +₹18.9k in 2026). That is 63 sessions, and the gain comes from 2026.
- **EN239 (state router).**
  - Impulses taken only in a confirmed persistent trend (10-minute path efficiency above 0.65) made **+₹14,196 on 67 campaigns**: 2023 +3,260, 2024 +5,513, 2025 +5,607, 2026 −184.
  - The best router cell nets +₹12,503, flagged CAPITAL_RISK_TRADEOFF (higher drawdown).
  - It is fragile: without its best day (29 Aug 2024) it nets +₹1,745.
- **EN240 (successor).** −₹29k to −₹41k, because its EN227 entries are bad.
  - Response-ranked contracts (+₹8.5k) and the hold model (+₹4.6k) help a little.
  - Context adds add nothing.

## 2026, as asked

- **NIFTY 2026 is negative for every parent-based book.** P21 is −₹6,250 (7 campaigns, 0 winners).
- **Only five cells end NIFTY 2026 positive, all small, and all lose overall:**
  - EN228 accepted breakouts: +₹2,638, +₹2,056, +₹1,104, +₹929;
  - EN230 θ3 midpoint: +₹1,093.
- **The 2026 trends are not cleaner on NIFTY.** The trend-gated impulse that worked in 2023–2025 was flat in 2026 (−₹184 on 16 campaigns).
- **SENSEX 2026 was better:**
  - P21 +₹3,576;
  - the impulse stream with P21 +₹18,858;
  - swing cells +₹3.3k to +₹4.3k.
  - That is 41 SENSEX sessions in 2026 (the SENSEX book starts in July 2025), too few to separate skill from one good year.

## What was carried into the owner's five slots (EN241–EN245)

**Kept:**
- the trend gate on impulses;
- the parent's lease runner;
- larger parent size, with a non-halting cash floor.

**Removed:**
- raw impulse chasing;
- learned models;
- new pickers;
- context-sized adds;
- unfiltered second streams.

**Tested as its own question:** fading impulses in choppy states (the asymmetry above).
