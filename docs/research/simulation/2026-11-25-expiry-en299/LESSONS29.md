# Round 29 lessons: EN299–EN313

**Scope.**
- Frozen at `ffb598a5` (29b; attempt 1 aborted unread, see IMPL29) and scored once: 345 ledgers.
- Cohorts: 197 NIFTY and 63 SENSEX minute expiry afternoons, all of them exposed history.
- Units: rupees after fees, normalized contracts.
- Reading the figures:
  - "Independent" = the sum of fresh ₹30,000 sessions.
  - "Continuous" = one chronological wallet.
  - "Paired" = cell minus its comparator, day by day.

## The plain answer

**No family produced a reliable successor or a large gain.** The best results are ₹1–2k improvements on L from two to eight changed campaigns. None passes the bootstrap lower bound.

The most useful finding is about capital, not signals:
- The cost-gate + paid-add combination survives the continuous wallet only under the protected cash floor.
- Under the legacy ₹4,000-drawdown brake it halts in March 2026 (ordinary fills).

### NIFTY: rows that beat L on both fill models

| Row | Adverse | Ordinary | Continuous adv / ord | 2026 continuous adv / ord | Drawdown | Entry +1 min | Changed campaigns |
|---|---:|---:|---:|---:|---:|---:|---:|
| L (EN275:0005) | 34,454 | 29,467 | 34,454 / 29,467 | 4,352 / 1,994 | 2,443 | −1,101 | — |
| **EN313:0008** cost gate + 0.5R add, protected floor | 35,717 | 31,426 | 35,717 / **31,426** | 5,368 / **3,962** | 2,583 | −743 | 8 |
| Same rule, legacy brake (EN302:0006) | 35,717 | 31,426 | 35,717 / 26,213 | 5,368 / **−1,543** (halt 2 Mar 2026) | 2,583 | −743 | 8 |
| **EN305:0001** remaining-hold bound, H 2 min, u 0 | 36,264 | 31,300 | 36,264 / 31,300 | 5,500 / 3,156 | 2,443 | **+7,112** | 2 |
| **EN304:0004** bank all after a 4-minute stall of a doubled option | 36,657 | 31,702 | 36,657 / 31,702 | 6,623 / 4,298 | 2,443 | **+3,713** | 3 |

**How the three leads made their money:**
- **EN313:0008** = 5 saved losers (+2.2k) and the 2 Mar 2026 add (+1.2k), minus one removed 12 Jun 2025 winner (−1.7k).
- **EN305:0001** = two exits: 1 Sep 2026 +1,148 and 12 Jun 2025 +662.
- **EN304:0004** = one exit: 2 Mar 2026 +2,446.

All three are inside noise: bootstrap lower ≤ 0, and family sign-flip p = 0.34 / 0.36 / 0.76.

### NIFTY 2026, day by day (adverse / ordinary)

| Day | L | EN313:0008 | EN305:0001 | EN304:0004 |
|---|---:|---:|---:|---:|
| 20 Jan | −266 / −214 | same | same | same |
| 10 Feb | 0 / −798 | same | same | same |
| 24 Feb | 0 / −532 | same | same | same |
| 2 Mar | 3,828 / 3,919 | 5,052 / 5,194 | 3,828 / 3,919 | 6,274 / 6,397 |
| 10 Mar | 0 / −490 | same | same | same |
| 21 Apr | 0 / −851 | 0 / 0 | 0 / −851 | 0 / −851 |
| 21 Jul | −539 / −416 | same | same | same |
| 1 Sep | 1,329 / 1,376 | 1,122 / 1,217 | 2,478 / 2,537 | 1,154 / 1,200 |

The 2026 improvements come from managing the same two winners better (2 Mar, 1 Sep). No family found new 2026 winners. Of the 43 NIFTY 2026 expiries, 35 have no L trade even under ordinary fills (39 under adverse).

**SENSEX.** L loses (−3,479 adverse) and every L-based family loses with it. The only SENSEX "improvements" are smaller sizes losing less (EN312, REF29:G1250).

## Family by family

| Family | Finding |
|---|---|
| EN299 two concurrent campaigns (P21 + L) | Independent NIFTY +33.6k (89k vs 56k), but **one trade is +30.7k** (28 Mar 2024, a trend campaign while P21 was held); without it about +2.8k. 2026 worse (−2.2k vs +0.6k). Both arms' continuous legacy accounts **halt on 22 Feb 2024** and stay at zero budget, so the extra trade is unavailable to the real account. SENSEX unchanged. Concurrency is not worth more engineering until the account brake is settled |
| EN300 keep capacity-blocked signals | Nearly inert: 17 signals queued, 14 expired inside the TTL, 1 reconsidered (+191, one day). A blocked signal's campaign usually lasts longer than 1–3 minutes |
| EN301 early h2 scout | +1.0k to +2.1k independent NIFTY in 5 of 8 cells, but very latency-fragile (entry +1: −4.5k to −8.4k vs L −1.1k), and several cells halt in continuous ordinary. Promotion vs scout-only: within ±1k |
| EN302 cost gate × paid add | Independent: every non-identity cell is small and positive (+0.6k to +1.4k adverse). Continuous ordinary: all gated/added rows **halt on 2 Mar 2026** under the legacy brake (2026 −1,543 / −1,012). No interaction beyond the sum |
| EN303 cushion before adding | **Inert: the cushion never binds.** At a ≥ 0.25R gain the extra spread never consumes the retained fraction |
| EN304 bank after deterioration | A 2-minute window sells too early (−6k to −16k). 4–6-minute windows: +1.0k to +2.2k, better 2026 and delay. The fixed-time control at the same delay is much worse (down to −20.7k), so the stall reading carries the information. Small sample (2–4 campaigns) |
| EN305 remaining-hold value | +1.7–1.8k at u 0–0.5, the same drawdown, and much better under entry delay. Sunk-cost double charge is slightly worse, as expected. The fixed 4-minute hold makes +4.6k but its 2026 ordinary continuous is −1.0k. Two to four campaigns changed |
| EN306 remember UNCERTAIN impulses | Negative everywhere (−0.05k to −2.6k). Without the state transition: −8.8k and the account halts. Impulses during UNCERTAIN are bad entries |
| EN307 OI for scouts | Not better than an activity-matched random veto (VETO_OPPOSITION +1,777 vs random +1,475; REQUIRE +614 vs +470). EN87's reading is hash-identical, so this is a fair test |
| EN308 quantity-aware cost gate | At planned size the gate passes almost every trade and reverts to L (−620); hurdle 2 removes most winners (−33k). **The cost gate works as a forecast-strength filter, not as fee accounting** |
| EN309 thesis check at send | Inert at zero delay (by construction). Under 1–2-minute delay, CANCEL turns L's −1,101 / −3,497 into +606 / −640, mostly by not trading (5–6 campaigns left). Better than random cancellation |
| EN310 bounded satellite | Inert: 2–3 satellite orders in 197 expiries, none filled at the 1% limit |
| EN311 added strike | Nearer/further strikes add nothing (−0.5k to −0.6k). SAME is the identity |
| EN312 headroom fraction | α < 1 **never helps**: it gives up profit at the same drawdown (5,000 cap: α 0.5 → 60.4k vs α 1 → 77.8k, both drawdown 5,574). At a 1,250 cap α is irrelevant. Bigger size is still just leverage |
| EN313 minimal composition | Under the protected floor every combination keeps its 2026 gain in both models (best 0008 above). At α = 0.5 the brake costs about 0.2k. **Composition does not fail, but it is a ₹1–2k effect** |

## Learnings for the next developer round

1. **Report the continuous account under both controllers.** Under the legacy brake, gains on paid exposure and the portfolio disappear behind halts: the P21+L portfolio halts in Feb 2024, A/C/V2 in Mar 2026. The PROTECTED floor removes these halts without top-ups. Any further sizing or add test is uninterpretable without it.
2. **Entries are still the ceiling.** L trades 20 of 197 NIFTY expiries; 35 of 43 2026 expiries have no trade. Fifteen families of exits, sizing, retries, scouts and memory moved results by ±₹2k. More variations on L will not reach the owner's goal; new entry sources or new data (fresh expiries, quote recordings) are needed.
3. **Exit timing on doubled winners is the only consistently positive exit idea** (EN304 W 4–6, EN305 H 2). It is robust to a one-minute entry delay, but rests on 2–4 campaigns.
4. **Things to stop testing:**
   - spread cushions (never bind);
   - satellites at no-chase limits (never fill);
   - retained or blocked signals with TTL ≤ 3 minutes;
   - remembered UNCERTAIN cues;
   - OI vetoes;
   - quantity-aware cost gates;
   - fractional headroom.
5. **Process.**
   - Smoke runs must print counts only; I broke this once and disclosed it.
   - Tests must cover every scoring arm (the first score crashed on a delay-arm-only path).
   - The inherited EN292 quota lapses at 14:30.

## Honest status

Nothing qualifies; this is studied history. If a forward paper comparison is authorized, the two cleanest mechanisms are:
- **EN313:0008**: the auditor's own composition, which survives the protected continuous wallet;
- **EN305:0001**: an exit add-on.

Both are small and unproven. No live, size or Production change follows from this round.
