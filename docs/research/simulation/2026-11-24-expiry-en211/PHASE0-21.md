# Phase zero (counts only, before any money): EN212–EN224

**Source and method.** Data comes from `phase0-21.json` (`phase21.py`), which asserts that no money field exists. Each cell was run against its registered comparator on adverse independent sessions. EN213 and EN223 were also run on the initial-only and joint one-bar delay arms.

**How labels are set.** Labels use NIFTY. For EN213 the initial-only delay arm sets the label, because its rescue only acts when an initial order is rejected. Labels were fixed here, and no cell was revised after reading these counts.

**Lessons applied from round 20.** No cell is NOT_IDENTIFIED: every registered mechanism changes at least one funded NIFTY path. Round 20 had 32 cells that never acted.

## Labels

| Label | Cells |
|---|---:|
| ACTIVE (support floor reachable) | 22 |
| BELOW_SUPPORT_FLOOR (5–9 changed states, or fewer than 10 sessions or 2 years) | 19 |
| ACTIVATION_LIMITED (fewer than 5) | 21 |
| REFERENCE_ALIAS (equals P21: EN212:0003, EN217:0002, EN220:0001) | 3 |

## Counts by family (NIFTY changed campaigns; SENSEX in brackets)

| Family | Changed campaigns per cell | Reading |
|---|---|---|
| EN212 | 17 / 11 / ref / 8 / 10 / 6 (1–3) | Earlier arms act widely. ATM cells change only 6–11 paths against their same-arm SAME counterparts. |
| EN213 | 1–5 on the initial-only delay arm (0) | That delay rejects 11 NIFTY initial orders. Rescue resubmits 5–8 of them, but only 1–5 fill, because the rescue also pays the delay and fast moves outrun a 4–12% fresh limit. **Limited by data: the support floor of 10 is unreachable.** At zero delay, all six cells are identical (1 rescue). |
| EN214 | 3–5 (1) | The adverse-futures requirement removes most premium-only stops. **Activation-limited.** |
| EN215 | 14 at the 0.25R arm, 7–9 at 0.5R (SENSEX has no EARLY sleeve) | At 0.25R, 14 campaigns arm: 4 confirm a partial runner and 10 bank everything. At 0.5R, 9 arm and 5–7 confirm. |
| EN216 | 3 (0) | Only 9 campaigns have an open tranche when the core exits on TIME or TARGET, and 3 pass the proof. **Activation-limited.** |
| EN217 | 10–19 (2–3) | Every unit acts. 0.125R, premium 15% and 0.125R-equivalent paths coincide (duplicate group). |
| EN218 | 4 at the 24,000 floor, 13 at 26,000 (1–2) | Independent sessions only see the opening allowance (6,000 or 4,000). The ratchet acts only in the continuous wallet. **Allocation support (20) is unreachable in independent sessions.** |
| EN220 | 7–13 (2) | PROTECTED cells at independent opening equal the 6,000 allowance. |
| EN221 | 6–10 (1–3) | 22–26 campaigns arm; 7–13 exit on the floor. |
| EN223 | 15 / 20 / 28 (2–5) | Wider limits change size on many campaigns. Under the initial delay they recover 7 of 9 lost campaigns at a 25% limit (35 vs 28). |
| EN224 | 5–7 (0) | 7 EARLY campaigns hit the parent's +100% target. |

## Duplicate paths (identical funded paths on every cohort)

- EN212:0001 = EN217:0001 = EN217:0004 (0.125R and premium 15% grant on the same bars).
- EN212:0004 = EN220:0003.
- EN212:0005 = EN217:0003 = EN220:0005.
- EN212:0006 = EN220:0007.
- EN213:0001–0006 at zero delay.
- EN214:0006 = EN214:0008.
- EN215:0001 = 0003 and 0002 = 0004 (two-lot partials round to one lot either way).
- EN216:0001–0004.
- EN218 ratchets on independent sessions.

## Affordability

- **EN218 / PROTECTED central.** The opening allowance is 6,000 (F0 24,000) or 4,000 (26,000). That leaves room for the 2,500 initial order but not both 2,500 adds. One-lot affordability never fails at opening: 0 zero-lot signal minutes; median 3 NIFTY lots and 2 SENSEX lots.

## Packet census (EN211 / EN219)

Source: `packets21.json`. Recorded packets exist for 2026-11-16 and 2026-11-17 only. That is one NIFTY expiry and no SENSEX expiry. Neither date is in the minute book (NIFTY ends 2026-10-27, SENSEX 2026-10-08).

**Status: UNAVAILABLE.** Neither family is scored. Unblocking them needs owner-approved read-only recorder exports plus same-day minute bars for at least 10 expiries per index.
