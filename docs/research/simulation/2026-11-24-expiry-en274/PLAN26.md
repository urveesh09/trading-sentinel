# Round 26 plan: EN274–EN278, the owner's five learning slots (Dev only)

**Request (owner, 24 Nov 2026).** "I give you five slots more in case you learn something while developing this go on and use them and try to get me something that will at least make our efforts worth it. Please learn from this and go and implement correctly."

**What round 25 taught (minute cohorts: 197 NIFTY / 63 SENSEX exposed expiries; adverse fills, independent sessions).**

1. **Not chasing matters, but only for streams that buy into moves.** EN266 caps the entry at about 2% over the decision ask.
   - Trend lease stream (TL60) on NIFTY: +₹29,286 vs +₹18,427. Paired +₹10,858, bootstrap 95% interval +₹3,993 to +₹18,568, family-maximum sign-flip p = 0.0015. Lower drawdown; 2026 +₹2,718 vs −₹1,343.
   - The parent (P21 entries without adds): −₹8,393 paired. Some of P21's winners were filled above 2%.
   - B's impulse stream: losses halve, but it stays deeply negative.
2. **B (round 24's index-only native stream) loses ₹65,358 on 197 NIFTY minute expiries.** Its +₹1,750 on three native days was not representative.
3. **Exit refinements barely act at normal delays.** These are the lock anchor (EN262), the soft warning (EN263) and lease evidence (EN265). The decision-anchored lock rescues the delayed Nov 19 SENSEX winner (+₹1,870) but costs the parent ₹9.8k–₹11.1k under one- or two-bar entry delays on minute history.
4. **No other family is significant.** EN269 (state filter), EN271 (cash floors), EN272/EN264 (B-only lesser losses) and EN273 (one add, which hurts) all fall short. EN270 is INELIGIBLE.

## The five slots (30 cells)

| Slot | Cells | Question |
|---|---|---|
| EN274 | stream exit {EARLY, LEASE} × cap {1%, 2%, 3%} | Inside the P21 + strict trend portfolio (EN243:0006 / S60), with the no-chase limit on the **stream only**: does the portfolio improve? Control ALL_SCOPE applies it to the parent too (expected to hurt). EARLY is compared with S60 and LEASE with S60L (the same portfolio with a lease-exit stream at the 8% chase) |
| EN275 | trend gate b {0.50, 0.55, 0.60} × cap {1%, 2%} | Does not chasing rescue the looser gates that lost or were fragile in round 23 (more expiries traded while staying positive)? Each b is compared with its own 8% stream (TL50/TL55/TL60) |
| EN276 | retry window W {1, 3, 5} min × cap {1%, 2%} | After a refused chase on TL60, a new marketable order at the **same** capped limit at each following bar while the trend state holds (router TREND plus same-signed 10-minute index and futures moves). Does it recover good entries without paying up? Control NO_RETRY |
| EN277 | add chase {1%, 2%, 4%} × book {P21, S60} | The parent's additions also buy into strength. Does capping the add chase help (inherited `chase20` key)? |
| EN278 | parent cap {₹2,500, ₹3,750, ₹5,000} × controller {LEGACY, PROTECTED22} | S60 with the 2% stream limit, the stream kept at ₹2,500 and the parent slot reserve = parent cap. Does scaling the parent work once the stream stops leaking (EN245 failed on stream losses)? Control NO_LIMIT |

**Pre-registered central cells** (stress and walk-forward):
- EN274 EARLY / 2%;
- EN275 b 0.55 / 2%;
- EN276 W 3 / 2%;
- EN277 S60 / 2%;
- EN278 ₹3,750 / PROTECTED22.

## Contracts

- engine25 (frozen at `5adecbf4`) with hooks26 wrappers.
- `limit26`: limit = min(inherited limit, down(decision ask × (1+cap))). Scope STREAM leaves parent orders untouched.
- `retry26`: each retry is a new submission (at most 6 a day, at most 2 campaigns); it never raises the limit.
- Money contract unchanged: ₹30,000, ₹10,000 day ceiling and one third of cash, 50% sweep, legacy ₹4,000 halt; PROTECTED 22,000/0.25 as a matched diagnostic. EN278 carries its controller as a cell axis.
- **Cohorts:** minute NIFTY 197, SENSEX 63 and BOTH 260. Native is not run: the three native days contain no TL60 campaign, and S60 there is P21's single Nov 17 trade.
- **Statistics, labels and screen:**
  - the same paired bootstrap, sign-flip family maximum and DEVELOPMENT_LEAD screen as round 25;
  - a walk-forward check for EN274/EN275: each year's cap chosen only from earlier years;
  - a regime split before and after the SEBI changes of 20 Nov 2024;
  - RISK_TRADEOFF where drawdown rises.

## Acceptance before money

1. Parity:
   - REF26 S60, P21 and TL60 equal the archived round-24 records (LEGACY and PROTECTED);
   - TL50 and TL55 equal the archived round-23 EN241:0002/0004;
   - EN278 ₹2,500/LEGACY equals EN274 EARLY/2%;
   - EN275 b 0.60/2% is compared with round-25 EN266:0001@TL60 (reported, not asserted).
2. Tests (`test26.json`):
   - scope;
   - stream cap;
   - retries bounded and valid;
   - NO_RETRY;
   - cash identity;
   - restart byte equality;
   - no-lookahead by future perturbation on real minute tapes.
3. Counts-only phase zero.
4. Freeze, commit, score once, `verify26.py`, `stress26.py`, `evaluate26.py`, `report26.py`.

**Honest limit.** These slots were designed after seeing round-25 results on the same exposed history. Anything they find is development evidence that can only be confirmed forward (new expiries) or on unseen data.

**Scope.** Research files only. No Production, runtime, normal F&O, configuration, broker or provider change; nothing pushed or deployed.
