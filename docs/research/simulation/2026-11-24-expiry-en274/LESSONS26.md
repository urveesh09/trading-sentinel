# Round 26 lessons: EN274–EN278, the owner's five slots

**Scope.**
- Designed from round 25, frozen at `b98f3642`, scored once.
- 55 configurations, 294 ledgers, on the minute cohorts: 197 NIFTY and 63 SENSEX expiry afternoons, all exposed history.
- Figures are rupees after fees under adverse fills, independent sessions, unless marked. "Paired" means cell minus comparator, day by day.

## The plain answer

**The useful result: a cleaner trend stream that refuses to chase (EN275).**

A trend lease stream that only buys when the option is within 1% of its decision price:

| NIFTY | Net | Same stream at 8% chase | Paired (bootstrap 95%) | 2026 | Drawdown | Campaigns (won) |
|---|---:|---:|---|---:|---:|---|
| EN275:0003, gate 0.55, cap 1% | **+34,872** | +17,166 | +17,706 (+7,146 … +28,426) | **+3,885** | **2,443** vs 4,196 | 23 (12) |
| EN275:0005, gate 0.60, cap 1% | **+34,454** | +18,427 | +16,027 (+7,916 … +24,724) | **+4,352** | **2,443** vs 4,736 | 20 (10) |
| EN275:0001, gate 0.50, cap 1% | +24,242 | +1,061 | +23,181 (+11,714 … +35,073) | −659 | 4,165 vs 4,715 | 36 (13) |

**Checks this result passes:**
- **Family-maximum sign-flip null:** p < 0.001.
- **Walk-forward.** Each year's cap is chosen only from earlier years; that picks 1% every year. Out-of-sample paired is positive in 2024, 2025 and 2026 at every gate (totals +13,935 / +15,809 / +18,731).
- **Regime split.** Gate 0.60 / 1% makes +29,964 before SEBI's 20 Nov 2024 expiry changes and +4,490 after.
- **2026 mechanism.** The stream keeps its two 2026 winners (2 Mar +3,828, 1 Sep +1,329) and skips eight 2026 losing entries.
- **Continuous wallet.** It never halts (the 8% streams at gates 0.50/0.55 halt).

**Where it is weaker than it looks:**
1. **Under ordinary fills** (closer to a real limit order) the gain is about **+7.3k to +8.5k**, not +16k to +23k. Under the adverse model, a 1% cap also selects bars that open slightly lower, which inflates the effect.
2. **It is thin.** 18–23 trades in 197 expiries, and it depends on 2024: without its best two days it is about flat (+297 / −121).
3. **It fails on SENSEX.** At 1% it loses −3.5k to −7.2k paired (4–9 trades, too few to judge).
4. **It depends on entering at the right minute.** With a one-bar (one-minute) entry delay every trend book turns negative. The no-chase versions still lose less than their bases.

## The other four slots

| Slot | Finding |
|---|---|
| **EN274** no-chase stream inside the P21 portfolio (EN243:0006) | **Not significant.** EARLY stream at 2%: +1,777 paired NIFTY (95% −8,730 … +11,306). Within one shared account the stream still takes slots from the parent's winners: P21 alone +58,691; P21 + the 1% lease stream +57,239; the same stream alone +34,454. Applying the limit to the parent too (ALL_SCOPE) is worse again. **The cleaned stream belongs in its own book, not in the parent's account** (two separate books were not tested as one account) |
| **EN276** retry inside the cap after a refused chase | **Worse than not retrying:** −7,626 paired vs NO_RETRY on NIFTY (95% −13,398 … −2,303). Refused chases are genuinely bad entries; buying them a minute later loses. The window W (1/3/5 min) is inert: no retry was refused twice |
| **EN277** no-chase additions on P21 / S60 | **Hurts:** −2.4k to −9.8k. The parent's additions, like its entries, need to chase. This confirms round 25: no-chase is for trend entries only |
| **EN278** scaling the parent once the stream is capped | **A capital trade-off, not a strategy improvement.** At ₹5,000 / PROTECTED22, NIFTY:<br>• wallet **₹1,18,425** vs ₹61,940;<br>• drawdown ₹7,326 vs ₹4,716;<br>• 2026 −2,386 vs −2,902.<br>Shared NIFTY+SENSEX account: wallet ₹1,52,670 with drawdown ₹8,275.<br>The legacy ₹4,000 halt stops the ₹3,750 and ₹5,000 books (wallets −966 / −475). Versus its NO_LIMIT control the stream limit adds nothing (−370); the gain is size. Compared with round 23's P21-alone EN242:0006 (wallet ₹1,05,202, drawdown ₹12,108, 2026 −10,980) it has a higher wallet, lower drawdown and better 2026, because the stream stays at ₹2,500 with the parent's slot reserved |

## What rounds 22–26 add up to

1. **The parent (P21) is still the core:** rare pullback entries plus the runner exit. Its entries and additions need to chase; every filter on them has hurt.
2. **Trend and impulse streams lose when they chase.** Refusing to pay more than about 1–2% over the decision price removes most of their losing entries and keeps the winners. On history this is the first stream that is positive in 2026, positive in every walk-forward year, and lower in drawdown than its base.
3. **Exit refinements around one known winner do not generalise.** Lock anchoring, soft warnings, lease evidence, cash floors and premium exits were all inert or harmful.
4. **More trades still does not mean more profitable expiries.** "Almost every expiry profitable" is not reachable with these entries. P21 trades 35 of 197 NIFTY expiries; the cleaned stream about 20.
5. **NIFTY 2026: P21's seven trades all lose.** The cleaned stream makes +3.9k to +4.4k in 2026 on 4–5 trades. That is still entries, not exits.

## Honest status

Nothing is qualified or deployable. These are development leads on already-studied history; the slots were designed after seeing round 25.

**The candidate to forward-test** is EN275:0005 (gate 0.60, 1% cap, NIFTY only), as its own paper book next to P21, on unseen expiries.

**Before any real money it needs:**
- a run on real quotes (the limit order's actual fills);
- latency well under a minute.
