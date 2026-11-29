# EN575: does the probe-failure sign transfer to 2024-25?

**Frozen label: SIGN_ONLY.** T stays positive on the 52 T1 dates at under half
its Day-0 size. It is not distinguishable from the same-day placebo (p = .177),
and without its two largest dates it is zero (-0.004). **The transfer is not
established.** No order was priced, so there is no money result. family-validator:
PASS ([VALIDATION.md](VALIDATION.md)). That means the work matches its plan and
the numbers reconcile, not that the idea works.

Freeze f98dbb9b, gates 475a817c, receipt `EN575-results.json`. A second
calculation (`recompute575-t1.json`) matches every probe, every per-date value
and the headline with **no mismatch**. Same author, so it tests the code, not the
reading of the rules.

## Gates

| Gate | Result |
|---|---|
| T1 dates with a counter-day cue (at least 30) | 41 of 52; 613 breaks, 432 returns, 202 counter-day |
| C2 index minute stamps, 2024 | start .923 on 2,288 minutes; end -.003 |
| C2 index minute stamps, 2025 | start .896 on 2,834 minutes; end .040 |

## The four contrasts (480 s)

| | Day 0 (mined) | T1 |
|---|---:|---:|
| **A. T, ATR units** | +0.453 (t 3.20) | **+0.205 (t 0.81)** |
| Placebo p (10,000 draws; Day 0 5,000) | .0068 | **.177** |
| Dates positive | 29 of 41 | 26 of 41 |
| T without its two largest dates | +0.346 | **-0.004** |
| T in points | +4.96 | +0.85 (without top two -0.41) |
| B. All returns continuing the break | 44.9% of 490, mean -1.96 points | 45.8% of 432, mean +0.39 |
| C. With-day excess, points (predicted at or below zero) | -0.34 | +0.80 (t 0.54); ATR +0.097 |
| D. T_pb, beyond a pullback of the same size | +0.364 (t 2.57) | **+0.151 (t 0.59)**; without top two -0.068 |

Placebo T over 10,000 shifts: mean -.005; 5th, 25th, 50th, 75th and 95th
percentiles -.381, -.156, -.004, +.148, +.367. The observed +.205 is inside it.

**Concentration.** 2024-04-10 has one cue worth +6.03 ATR. Without that single
date T is +0.060, without two -0.004, without three -0.056. The other tail is
just as large: 2024-02-15 is -5.02. On Day 0, dropping the largest date only
moved T from .453 to .395.

**Why TRANSFERRED fails.** It needs p <= .05 and a positive T without the two
largest dates; both fail. T > 0 and T_pb > 0, so the frozen label is SIGN_ONLY.

**Power.** The observed T is about 45% of Day 0. Planning put one-sided 5% power
at about 47% for half the Day-0 effect with 40 dates, so a miss at this size is
unsurprising. It is also consistent with no effect.

## Predeclared secondaries (none can replace T or T_pb)

| Secondary | T (ATR) | t | Without two largest | Cues / dates |
|---|---:|---:|---:|---|
| 180 s | +0.097 | 0.63 | -0.055 | 202 / 41 |
| 900 s | +0.181 | 0.66 | -0.000 | 202 / 41 |
| T_pb, decile bins | +0.163 | 0.61 | -0.072 | 198 / 41 |
| T_pb, 300 s look-back | +0.261 | 1.09 | +0.046 | 198 / 41 |
| Before 2024-11-20 | +0.604 | 1.07 | +0.087 | 79 / 15 |
| 2024-11-20 to 2025-08-31 | -0.042 | -0.13 | -0.333 | 66 / 17 |
| From 2025-09-01 | +0.008 | 0.03 | -0.356 | 57 / 9 |
| Down probes (S1 would buy the call) | +0.856 | 2.09 | +0.423 | 72 / 22 |
| Up probes (S1 would buy the put) | -0.384 | -1.32 | -0.536 | 130 / 26 |
| Paid population | +0.249 | 0.87 | +0.012 | 167 / 36 |
| Refused by the paid rule | -0.463 | -0.79 | -0.981 | 35 / 9 |
| Dates with U share at least 80% | +0.192 | 0.66 | -0.057 | 191 / 35 |
| Without cues at seconds 0-5 (C3) | +0.179 | 0.70 | -0.032 | 176 / 41 |
| Exact-paise arithmetic (p .176; T_pb +0.143) | +0.205 | 0.81 | -0.004 | 202 / 41 |
| Index-minute day direction (parity versus cash) | +0.266 | 1.06 | +0.058 | 202 / 41 |

**Do not pick the down-probe row.** It is one of many unadjusted cuts, seen after
scoring. On Day 0 both sides were positive (down +0.328 on 84 cues, up +0.416 on
129), so the split does not repeat. Any one-sided rule would need its own
registration and unused data.

Day-direction side of counter-day cues: 57.4% positive at 480 s, mean +1.93
points (Day 0: 60.6%, +6.05). The excess over the same date's null is smaller
(+0.85). T_pb recent-move gap, cue minus matched bin, in points: median +0.13
with quintile bins and +0.03 with deciles. Exact paise gives the same break,
return and counter-day totals, so the Day-0 tie question does not move this
result.

**Parity versus cash.** Over 5,358 minute ends, U minus the index minute close
has median -0.10 points, median absolute 5.2, and 10th to 90th percentile -10.3
to +11.4. The day direction from U agrees with the last completed index minute
on 197 of 202 cues (97.5%).

## Coverage limit

The source needs 48 of 60 seconds in each of eleven segments, so thin U gives no
setup. This follows the frozen rule; no date was dropped.

| U share 13:00-15:00 | Dates | With a cue | Breaks per date |
|---|---:|---:|---:|
| under 80% | 16 | 6 | 1.6 |
| 80% to under 95% | 12 | 11 | 8.7 |
| 95% or more | 24 | 24 | 20.2 |

The test therefore rests mainly on dates where both opening-strike legs still
traded densely in the afternoon. 2024-07-11 has no U after 13:00 because its
source option rows stop at about 11:28.

## What the frozen rules allow next

SIGN_ONLY leaves the money stages open (EN576 needs only T > 0) and keeps C1
sealed until EN583's triggers, where the direction bar is p <= .05. It does not
require them. Money stages would reuse the same 52 T1 dates, so they cannot
confirm this direction result; only C1 could, and it can be opened once. This is
not a successor, a profit claim or a deployment permission.

## Per date

x is the date's excess over its own null in ATR units; points is the same excess
before scaling.

| Date | U share | Breaks | Returns | Counter-day | x (ATR) | Points | Pullback x |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2024-01-04 | 86% | 6 | 5 | 5 | +0.84 | +1.94 | +0.92 |
| 2024-01-18 | 82% | 4 | 3 | 2 | -0.89 | -5.59 | -0.65 |
| 2024-02-01 | 76% | 0 | 0 | 0 | - | - | - |
| 2024-02-15 | 83% | 6 | 4 | 2 | -5.02 | -56.53 | -5.13 |
| 2024-02-29 | 87% | 2 | 2 | 1 | +1.90 | +19.69 | +2.05 |
| 2024-03-14 | 79% | 1 | 0 | 0 | - | - | - |
| 2024-03-28 | 63% | 0 | 0 | 0 | - | - | - |
| 2024-04-10 | 83% | 5 | 2 | 1 | +6.03 | +31.29 | +6.27 |
| 2024-05-02 | 89% | 9 | 5 | 4 | +1.58 | +10.58 | +1.45 |
| 2024-05-16 | 84% | 4 | 2 | 0 | - | - | - |
| 2024-05-30 | 100% | 26 | 16 | 6 | +0.52 | +4.23 | +0.10 |
| 2024-06-13 | 95% | 19 | 17 | 10 | +0.12 | +0.60 | +0.10 |
| 2024-06-27 | 89% | 15 | 10 | 2 | +1.23 | +14.28 | +1.35 |
| 2024-07-11 | 0% | 0 | 0 | 0 | - | - | - |
| 2024-07-25 | 99% | 23 | 21 | 12 | +0.04 | +0.26 | -0.07 |
| 2024-08-08 | 99% | 20 | 12 | 9 | +0.79 | +12.30 | +0.69 |
| 2024-08-22 | 99% | 19 | 16 | 7 | +0.08 | +0.28 | +0.60 |
| 2024-09-05 | 99% | 22 | 17 | 7 | +0.85 | +2.97 | +0.62 |
| 2024-09-19 | 92% | 21 | 19 | 8 | +0.67 | +4.62 | +0.47 |
| 2024-10-03 | 91% | 16 | 10 | 3 | +0.32 | +2.81 | +0.03 |
| 2024-10-17 | 49% | 0 | 0 | 0 | - | - | - |
| 2024-10-31 | 66% | 0 | 0 | 0 | - | - | - |
| 2024-11-14 | 52% | 0 | 0 | 0 | - | - | - |
| 2024-11-28 | 57% | 2 | 2 | 2 | -0.72 | -8.77 | -0.30 |
| 2024-12-12 | 82% | 6 | 4 | 3 | -2.16 | -6.84 | -1.68 |
| 2024-12-26 | 69% | 1 | 1 | 0 | - | - | - |
| 2025-01-09 | 72% | 6 | 4 | 2 | -0.26 | -1.09 | -0.25 |
| 2025-01-23 | 88% | 10 | 2 | 1 | +2.55 | +11.29 | +2.56 |
| 2025-02-06 | 72% | 4 | 4 | 2 | +1.73 | +6.51 | +2.30 |
| 2025-02-20 | 73% | 3 | 1 | 1 | +0.11 | +0.45 | +0.17 |
| 2025-03-06 | 75% | 2 | 2 | 1 | -0.76 | -6.22 | -1.01 |
| 2025-03-20 | 70% | 0 | 0 | 0 | - | - | - |
| 2025-04-03 | 72% | 6 | 5 | 3 | +1.62 | +3.42 | -0.67 |
| 2025-04-17 | 60% | 0 | 0 | 0 | - | - | - |
| 2025-04-30 | 100% | 22 | 16 | 5 | -2.07 | -4.29 | -2.40 |
| 2025-05-15 | 99% | 18 | 11 | 3 | +0.37 | +6.86 | +0.49 |
| 2025-05-29 | 100% | 19 | 14 | 7 | -0.62 | -4.85 | -0.43 |
| 2025-06-12 | 98% | 23 | 15 | 5 | +0.10 | +1.21 | +0.76 |
| 2025-06-26 | 98% | 22 | 15 | 8 | +0.98 | +12.67 | +0.76 |
| 2025-07-10 | 100% | 20 | 17 | 5 | +0.47 | +2.78 | +0.32 |
| 2025-07-24 | 99% | 21 | 15 | 6 | +0.31 | +2.12 | +0.05 |
| 2025-08-07 | 100% | 21 | 14 | 7 | -1.88 | -17.40 | -1.56 |
| 2025-08-21 | 100% | 20 | 16 | 5 | -0.47 | -2.44 | -0.48 |
| 2025-09-02 | 100% | 22 | 11 | 6 | -0.92 | -10.70 | -0.86 |
| 2025-09-16 | 98% | 14 | 6 | 4 | +1.96 | +9.80 | +1.86 |
| 2025-09-30 | 98% | 20 | 16 | 8 | +0.60 | +5.50 | +0.25 |
| 2025-10-14 | 97% | 18 | 13 | 9 | -0.47 | -4.60 | -0.60 |
| 2025-10-28 | 97% | 17 | 12 | 7 | -0.16 | -1.67 | -0.38 |
| 2025-11-11 | 99% | 26 | 16 | 6 | +0.37 | +2.98 | +0.25 |
| 2025-11-25 | 98% | 18 | 13 | 5 | -0.59 | -4.36 | -0.76 |
| 2025-12-09 | 97% | 18 | 12 | 4 | +0.17 | +1.65 | -0.03 |
| 2025-12-23 | 97% | 16 | 14 | 8 | -0.89 | -2.92 | -0.96 |

## Commands

```bash
$PY -B -W error::RuntimeWarning $D/test_estimand575.py          # 9 OK
$PY -B -W error::RuntimeWarning $D/score575.py d0 <out.json>     # 291 planner numbers, 0 mismatches
$PY -B -W error::RuntimeWarning $D/recompute575.py D0 <out.json> # 0 mismatches
$PY -B -W error::RuntimeWarning $D/recompute575.py T1 <out.json> $D/EN575-results.json
```
