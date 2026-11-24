# Round 21 lessons: EN211–EN225

**How to read the numbers.**
- NIFTY, modelled, after fees, adverse fills, on independent ₹30,000 sessions, unless a continuous wallet is named.
- "Paired" means the cell minus its registered comparator.
- All history was already studied (exposed), so these are descriptive results, not qualification.
- **No development nominee.** Statuses on the primary cohorts: INCONCLUSIVE 102, FAIL 15, CAPITAL_RISK_TRADEOFF 7, REFERENCE_ALIAS 6.

## The plain answer to "make every expiry profitable"

**This parent cannot do it.**
- **NIFTY:** P21 trades on 35 of 197 expiries (18%) and wins 14. In 2026 it traded 7 of 43 expiries and **lost all 7** (−₹6,250).
- **SENSEX:** P21 traded 2 of 41 expiries in 2026: one winner, +₹3,576 total.
- **One shared account:** 9 trades in 84 expiries in 2026, 1 winner, −₹2,673.
- **Native E03.2** (one lot, 2,500 day ceiling) trades more often, 58 of 197 NIFTY expiries, but is break-even: +₹525 over four years, −₹2,456 in 2026.
- No management, sizing, add or exit rule tested here turns 2026 positive on NIFTY. All seven 2026 entries were losers, and a rule can only resize, add to, or exit a trade that already exists.

| Book (adverse, independent) | 2023 | 2024 | 2025 | 2026 | Total | Without best 2 days | Continuous wallet | Halted days |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Native E03.2, NIFTY | −2,634 | 3,805 | 1,809 | −2,456 | 525 | −1,944 | 525 | 0 |
| No adds, NIFTY | 765 | 45,285 | 8,346 | −4,753 | 49,643 | 7,128 | 49,861 | 8 |
| Round-18 lead (EN187:0012), NIFTY | 1,551 | 47,609 | 9,363 | −5,563 | 52,959 | 9,990 | 54,105 | 22 |
| **P21 (EN202:0001), NIFTY** | 2,835 | 49,876 | 12,230 | **−6,250** | 58,691 | 11,930 | 59,109 | 27 (from 28 Apr 2026) |
| P21, SENSEX | — | — | 12,739 | **3,576** | 16,315 | 4,558 | 16,315 | 0 |
| P21, both indices in one account | 2,835 | 49,876 | 24,969 | −2,673 | 75,006 | 28,245 | 71,636 | 52 |

## What each family taught (where it won and lost)

Full detail is in `ANATOMY21-days.md`, `ANATOMY21-tables.md` and `YEAR21.md`.

1. **EN212, earlier arm × added contract.**
   - **Earlier still helps on the full history, but not in 2026.** 0.125R same-contract adds make +₹9,997 over no adds. That is ₹949 more than 0.25R, from 8 winning days (+₹16,474) against 8 losing days (−₹6,477).
   - The cost: 2026 gets worse (−₹3,078), drawdown rises to ₹4,716, and the result fails the delay, bad-fill, latest-40 and 2026 checks.
   - **ATM does not cooperate with early adds.** Against the same-arm, same-contract cell, ATM adds score −₹328 at 0.125R, +₹876 at 0.25R and −₹44 at 0.5R.
2. **ATM adds are mostly an affordability filter, not a better contract.** At the ₹2,500 add cap, 19 of 35 ATM add attempts could not buy one lot. That includes every 2026 attempt (ATM premium ₹39–65 × 65 units). The ATM "2026 = 0 loss" is simply no purchase.
3. **EN213, rescuing a delayed initial order, recovers almost nothing.**
   - Under the one-bar initial delay, only 11 NIFTY initial orders are rejected.
   - The rescue fills 1–5 of them. The best cell (one bar, 12% fresh limit) makes +₹2,036, from one rescued winner on 30 Dec 2025 (+₹2,820) and a −₹726 loser on 13 Feb 2025.
   - It **never** recovers 28 Mar 2024, because the rescue also pays the delay and that runaway outpaced a 12% fresh limit.
   - The support floor is unreachable.
4. **EN223 (my slot), a wider initial limit, is the real delay lever, at a price.**
   - With a 25% limit, the initial-delay book keeps the 28 Mar 2024 winner: **+₹24,835 against P21 under the same delay**, of which +₹27,196 is that single day.
   - Without the best two days it is −₹5,017.
   - At zero delay, the same limit costs **−₹14,859**, because sizing at the wider limit buys fewer lots, including on that winner (−₹9,172 that day).
   - 12–16% limits do neither job (−₹3,405 / −₹4,493 at zero delay; −₹1,087 / +₹1,944 under delay).
   - **Lesson: the delay fragility is one fast runaway trade meeting an 8% limit.** Paying for limit tolerance on every trade is expensive. Measure real fill latency before choosing.
5. **EN214, the add stop on a broken thesis, is mostly inert.**
   - It changes 3–5 campaigns. Most cells make +₹337 to +₹626, from 2 small saves.
   - The 10%, futures-only, one-read cell loses −₹5,190, because it sold an add on the 27 Jun 2024 runner (−₹4,746).
   - Requiring an adverse underlying move removes the premium-only false stops of round 20, but the remaining stops are too few to judge.
6. **EN215, early banking with a runner, cuts winners.**
   - Every cell loses ₹6,105–9,184 against no adds.
   - At the 0.25R arm, 10 of 14 armed campaigns fail the continuation proof and bank everything far below the +100% target (−₹2,121 on 22 Jun 2023, −₹1,645 on 22 Feb 2024).
   - It helps 2026 by only +₹1,181 (2 Mar 2026 banked before the trail loss).
7. **EN216, giving added lots their own horizon, loses.**
   - Only 9 campaigns have an open add when the core exits on TIME or TARGET, and 3 pass the proof. Those 3 lost ₹2,212 after the core sold.
8. **EN217, the unit of permission: futures noise grants adds best, but with more risk.**
   - **Futures 0.5 noise units:** +₹14,125 over no adds (+₹5,077 over P21), wallet ₹64,378 against ₹59,109. But drawdown is ₹4,762 against ₹4,175, 2026 is −₹2,626, and it fails delay, bad-fill, latest-40, 2026 and beats-P21 on drawdown.
   - **Premium 30%:** +₹9,858 with drawdown ₹4,293 (2026 −₹686).
   - **Premium 15%** produces exactly the same paths as 0.125R.
   - **R-based permission is not obviously distorted.** The price-based units grant on nearly the same bars.
9. **EN218, protected cash, trades survival for drawdown.**
   - The 24,000 floor removes P21's 27 halted days. But the wallet ends lower (₹57,373 against ₹59,109) with **higher** drawdown (₹6,814 against ₹4,175), because the legacy steps no longer shrink size during losing runs.
   - At that floor the ratchet never binds. At 26,000 it starves the book (₹45,017 at a 0% ratchet; ₹35,845 at 25–50%).
   - Every cell loses to the matched headroom controller.
10. **EN220, the fixed interaction: the early arm carries the value; ATM and PROTECTED add none.**
    - Best cell (0.25R, ATM, legacy): +₹9,924 over no adds; +₹2,712 without the best two days.
    - Component contributions:
      - early arm: +₹6,377, wallet +₹5,515;
      - ATM: +₹876, wallet −₹186;
      - PROTECTED (on the 0.25R/SAME cell): −₹2,402.
    - So the components check fails.
11. **EN221 (my slot), the earned floor, is the worst idea of the round.** It loses ₹13,420–15,982. Locking in break-even after a small gain sold the 27 Jun 2024 runner (−₹10,643) and the 22 Jun 2023 target (−₹6,325). In 2026 it saves only +₹1,032. Small early give-backs are the price of the tails that pay for everything.
12. **EN224 (my slot), the EARLY target: +100% is already the best of the four.**
    - +75% loses −₹8,535. +150% loses −₹8,264. +200% loses −₹6,989: two late +₹3.8–3.9k winners against give-backs of −₹4.1–4.3k.
    - At +200%, the **ordinary**-fill wallet hit the permanent ₹4,000 drawdown halt on 7 Mar 2024 and missed the 28 Mar 2024 winner (−₹1,768 final). Under the legacy controller, path luck decides whether the book survives to its one big day.
13. **EN222 (my slot), one account across NIFTY and SENSEX, helps capital, not 2026.**
    - P21 in one account: ₹71,636, but 52 halted days.
    - The 0.25R/ATM interaction cell, run as one account, reaches ₹73,387 with **no halt** and ₹3,945 drawdown; its 2026 is −₹1,017. I chose this cell after reading results, so treat it as descriptive.
    - No adds in one account: ₹61,972, no halt.
    - Shared capital smooths the path because SENSEX's 2025–26 winners fund NIFTY's 2026 losses. It does not create a 2026 edge.
14. **EN225 (my slot): are 2026 trends stronger? Partly, and not in a way this parent captures.**
    - 2026 NIFTY afternoons (13:00–15:14) have the **widest median range** (0.45%, against 0.35–0.42%) and the **most ≥0.5% days** (18.6%).
    - But the median net move is unchanged (0.17%) and directional efficiency is middling (0.076). More of the movement is back-and-forth.
    - The parent's 10 signals in 2026 pointed the right way at 12 minutes 70% of the time, yet the average signed 12-minute move was **−0.78 noise units**: the three wrong signals were large reversals.
    - Being right more often in small moves does not pay option premium and charges. Being wrong in big reversals hits the stops.
15. **EN211 / EN219 are UNAVAILABLE.**
    - Recorded packets exist for 16–17 Nov 2026 only: one NIFTY expiry, outside the minute book.
    - Second-level execution and quote-event entries cannot be scored.
    - Unblocking needs owner-approved read-only recorder exports for at least 10 expiries per index, with matching minute bars.

## What to keep, drop or ask

- **Keep as descriptive leads (not candidates):**
  - early gain-only adds (0.125–0.25R, or the futures-noise unit at 0.5);
  - one shared NIFTY+SENSEX account.
- **Drop:**
  - break-even or earned floors (EN221);
  - EARLY banking at a net arm (EN215);
  - add tail horizons (EN216);
  - target changes (EN224);
  - protected-cash floors at 24–26k (EN218);
  - ATM adds as a contract idea (affordability artefact).
- **The 2026 problem is entry quality, not management.** All seven 2026 NIFTY entries lost. The next useful work is on new entry evidence. Re-cutting the same 37 campaigns again is not.
- **Owner decisions:**
  1. Measure real paper fill latency: it decides whether a wider initial limit (EN223) is worth its zero-delay cost.
  2. Approve recorder exports so EN211 and EN219 can be tested at all.
  3. Run a forward or unseen-data test of the early-add lead only.
