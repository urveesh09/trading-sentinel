# Round 21 anatomy

These are descriptive post-score views, never selections. Each source table covers:
- `ANATOMY21-days.md`: every NIFTY cell's won and lost sessions, with the biggest single gain and loss and the campaign shape change behind each;
- `ANATOMY21-tables.md`: every cell on NIFTY and SENSEX (paired, won, lost, without the best two days, 2026, wallet, drawdown, halts, shared-account wallet, the three delay arms, failed checks);
- `YEAR21.md`: references and the highest-wallet cell per family, year by year, with 2026 separate;
- `summary21.json` / `attribution21.json`: machine-readable versions, including every changed session.

## Highest continuous-wallet cell per family (NIFTY; adverse)

| Family | Cell | Status | Paired vs comparator | Won / lost | 2026 paired | Wallet (P21 = 59,109) | Shared account |
|---|---|---|---:|---|---:|---:|---:|
| EN212 | 0.125R SAME | CAPITAL_RISK_TRADEOFF | +9,997 vs no adds | +16,474 (8 days) / −6,477 (8) | −3,078 | 61,099 | 75,005 |
| EN213 | 2-bar, 12% (initial delay arm) | INCONCLUSIVE | +995 | +2,820 (1) / −1,825 (4) | −644 | 59,023 | 71,550 |
| EN214 | 25% JOINT 1 read | INCONCLUSIVE | +626 | +999 (2) / −373 (1) | 0 | 60,577 | 68,918 |
| EN215 | 0.25R, ½, 2 reads | FAIL | −6,105 vs no adds | +4,297 (5) / −10,402 (8) | +1,181 | 43,538 | 55,866 |
| EN216 | 6 min JOINT | INCONCLUSIVE | −2,212 | 0 / −2,212 (3) | 0 | 56,897 | 69,424 |
| EN217 | futures 0.5 noise | CAPITAL_RISK_TRADEOFF | +14,125 vs no adds | +20,876 (10) / −6,752 (7) | −2,626 | 64,378 | 78,518 |
| EN218 | 24,000 floor, 50% ratchet | INCONCLUSIVE | −2,402 | 0 / −2,402 (4) | 0 | 57,373 (0 halts, DD 6,814) | 73,688 |
| EN220 | 0.25R SAME LEGACY (= P21) | REFERENCE_ALIAS | +9,048 | +13,396 / −4,348 | −1,496 | 59,109 | 71,636 |
| EN221 | 0.15R arm, 0.10R floor | FAIL | −13,420 | +3,627 / −17,046 | +1,032 | 42,733 | 44,038 |
| EN223 | 12% limit | FAIL | −3,405 | +1,660 / −5,065 | −249 | 56,078 | 65,134 |
| EN224 | +200% target | INCONCLUSIVE | −6,989 | +7,744 (2) / −14,733 (5) | 0 | 53,569 | 66,671 |

**SENSEX.** Cells change at most 2–3 of its 6 campaigns. The largest paired results are +₹4,433 (0.125R) and +₹3,899 (0.25R ATM). Nothing reaches the support floor.

## The trades that decided the round

- **28 Mar 2024, NIFTY LATE put, +₹36,641 in the parent.**
  - Under any one-bar entry delay, the 8% limit rejects it.
  - A 25% limit keeps it (+₹27,196 under delay) but buys fewer lots at zero delay (−₹9,172).
  - The rescue rule never recovers it.
- **27 Jun 2024, NIFTY LATE call.**
  - Early adds earn +₹4,246 here.
  - The earned floor sold it (−₹10,643) and the 10% futures thesis stop sold an add (−₹4,746).
- **2 Mar 2026, NIFTY EARLY call that became a trail loss.**
  - It is the worst day for every early-add rule (−₹1,330 to −₹1,496).
  - It is the best day for every rule that buys less or exits earlier: ATM unaffordability, banking, earned floor.

## 2026 in one line

NIFTY 2026 stays negative under every rule. The parent's seven 2026 campaigns all lost. The best any cell does is one winning 2026 session: EN215 banks 2 Mar 2026 early, and its 2026 total is still −₹3,573.
- The best 2026 improvement of any cell is +₹2,300, and it comes from not buying.
- SENSEX 2026 stayed positive (+₹2,190 with no adds, +₹3,576 for P21).
- The shared account loses ₹1,017–5,055 in 2026, depending on the cell.
