# EN582 SENSEX direction stage: SIGN_ONLY, no SENSEX pass

**The frozen verdict is SIGN_ONLY under both tie readings. This is not
SENSEX_PASS.** Under amendment A1 (G2) the S1 line closes for this round:
EN576-EN581, the EN582 money stage and EN583 are NOT_OPENED, no S1 order is
priced, and the sealed cohort C1 stays sealed.

This is a direction test. No order, fill, fee or money was computed, so it is
neither a losing trading result nor a profitable one. SIGN_ONLY is not a
falsification. EN575's label (transfer to 2024-25 NIFTY not established) is
unchanged. family-validator: **PASS** ([VALIDATION.md](VALIDATION.md)).

## Gates, all passed before the one score

| Gate | Result |
|---|---|
| Stamp test (a), 8 dates with a 1 s index | PASS: 510/510 complete minutes match as start stamps (99.9% needed), 11/510 = 2.2% as end stamps (5% maximum). 935 incomplete minutes are reported, not gated |
| Count gate (at least 30 dates) | PASS: 57 of 63 dates with a counter-day cue (19 of 2025, 38 of 2026); 1,204 probes, 876 returns, 412 counter-day, the same under exact paise |
| Stamp test (b), per year | PASS: 2025 .632 start against .167 end (2,468 minutes); 2026 .757 against .074 (4,956 and 4,954) |

## The four-part rule

T is the mean per-date move after a counter-day return in the day's direction,
minus a same-date baseline, in ATR units.

| | Day 0, NIFTY 2026 (mined) | T1, NIFTY 2024-25 | **SX, IEEE (primary)** | **SX, exact paise** |
|---|---|---|---|---|
| T, above 0 needed | +0.453 | +0.205 | **+0.047** (passes) | **+0.049** (passes) |
| placebo p, .05 or less needed | .0068 | .177 | **.361** (fails) | **.356** (fails) |
| T without its two largest dates, above 0 needed | +0.346 | -0.004 | **-0.003** (fails) | **-0.001** (fails) |
| T_pb (beyond a similar pullback), above 0 needed | +0.364 | +0.151 | **+0.058** (passes) | **+0.061** (passes) |
| t value | 3.20 | 0.81 | 0.45 | 0.47 |
| cue dates positive | 29/41 | 26/41 | 30/57 | 30/57 |

Day 0's p uses its 5,000 draws; the others use 10,000.

## What the number can and cannot say

* The placebo's middle 90% runs from -0.208 to +0.211. An observed +0.047 is
  ordinary under no effect.
* The standard error is about 0.10. A rough two-standard-error range, -0.16 to
  +0.26, holds both zero and T1's +0.205 and stops well short of Day 0's +0.453.
  This range is a description added after scoring, not part of the rule.
* The A1 planning table put a pass at 75-96% for a full Day-0-size effect and at
  31-37% for a T1-size effect. So the miss counts against a Day-0-size effect on
  these dates. It cannot tell a weak effect from none.
* In plain moves, signed by the day direction and without the baseline: of the
  412 cues, 52.9% were positive at 480 s and the mean was -0.63 index points.

## By calendar year

| Reading, year | Cue dates / cues | T | t | T without two largest | T_pb |
|---|---|---|---|---|---|
| IEEE 2025 | 19 / 120 | **-0.062** | -0.25 | -0.215 | -0.047 |
| IEEE 2026 | 38 / 292 | +0.102 | 1.04 | +0.033 | +0.111 |
| Exact 2025 | 19 / 120 | **-0.062** | -0.25 | -0.215 | -0.047 |
| Exact 2026 | 38 / 292 | +0.104 | 1.07 | +0.036 | +0.115 |

Neither year is clearly different from zero. The 2026 value is far below the
2026 NIFTY dates the rule came from. With about 20 dates, the 2025 sign alone
says little.

## Predeclared secondaries (IEEE)

None can pass or rescue the verdict.

| Secondary | Dates / cues | Value | t |
|---|---|---|---|
| 180 s horizon | 57 / 412 | +0.104 | 1.40 |
| 900 s horizon | 57 / 412 | +0.211 | 1.51 |
| T_pb, decile bins | 57 / 412 | +0.060 | 0.59 |
| T_pb, 300 s window | 57 / 409 | +0.090 | 0.87 |
| With-day returns (comparison class) | 56 / 464 | +0.077 | 0.70 |
| Up probes | 37 / 208 | +0.273 | 1.28 |
| Down probes | 33 / 204 | -0.408 | -2.02 |
| Paid population (fresh leg, one lot admitted) | 56 / 375 | +0.112 | 1.00 |
| Refused by the paid rule | 12 / 37 | -0.002 | -0.01 |
| Seconds 0-5 excluded (C3, never adopted) | 57 / 372 | +0.077 | 0.74 |
| U coverage 80% or more | 57 / 412 | +0.047 | 0.45 |
| Period before 2024-11-20 | none | empty | |
| Period 2024-11-20 to 2025-08-31 | 4 / 21 | -0.691 | -0.81 |
| Period from 2025-09-01 | 53 / 391 | +0.103 | 1.12 |

* **Counter-day is not special here.** With-day returns scored +0.077 against
  +0.047 for counter-day returns.
* **The probe-side split reverses.** On T1, down probes were +0.856 and up
  probes -0.384. On SX, down probes are -0.408 and up probes +0.273. Choosing a
  side after T1 would have picked the side that did worst here. Neither split is
  a rule.
* The 80% coverage subset is the same 57 dates: all six dates without a cue
  value are below 80%. One, 2025-10-16, has no U in the window because its
  source data stops early. Median U coverage is 99.8%.
* Exact paise changes 6 returns on 6 dates. No total or label changes.

## Parity against the cash index

* U minus the last index minute close, over 7,207 minute ends: median +3.75
  points, median absolute 15.34.
* Day direction from U and from the last completed index minute agrees on 400 of
  412 cues (97.1%).
* Signing cues and baseline by the index direction gives T +0.027, without the
  two largest -0.030. This labelled sensitivity does not change the reading.

## Limits

* These dates are rule-unseen but calendar-exposed: older rounds priced other
  rules on them.
* SENSEX is not an independent market. 38 of the 57 cue dates are from 2026, the
  period that produced the rule, on alternate days.
* One-minute index outcomes; no queue, depth, latency or cost claim.
* The second calculation has the same author as the scorer. It reuses
  EN575's standard-library raw reader, IEEE series and minute move; the rest is
  rewritten. It matched every per-date value, probe, count, label, year row and
  both stamp tests under both readings, with no mismatch. It does not recompute
  the secondaries in the table above or the parity-against-cash figures;
  family-validator recomputed those with its own code and they match.

## Files

| File | Content |
|---|---|
| `stamp-a-582.json`, `count582.json`, `stamp-b-582.json` | the three gates |
| `freeze582.json` | rules and file hashes, committed before any SENSEX probe |
| `EN582-results.json` | the one score, with per-date values and probes (SHA256 a3d7a4e6...1d1431) |
| `recompute582-sx.json` | second calculation, no mismatch (SHA256 50072add...bd013) |
| `d0-582.json`, `recompute582-d0.json` | Day-0 dry run of the same code; not evidence |

Commits: freeze `ea4179e2`, gates `a186d2bd`, then the result commit.
