# Prompt-fill re-test: results

**No arm passes.** SENSEX CROSS comes closest. At 20 ticks its total and both
years are positive, but without its two best days it loses Rs 684.

Method: [PLAN.md](PLAN.md), committed before scoring (`c05026e2`). All dates were
already seen. Amounts are rupees after modeled fees, one lot, summed over
separate one-day books (Rs 30,000 cash, Rs 10,000 allowance), not one account.
**The filled open is the first trade of the minute and can come slightly before a
real order arrives.** These are trade prints, not quotes.

## Verdicts (20 ticks, chosen side)

| Book | Trades | Net | By year | Without best two days | Verdict |
|---|---|---|---|---|---|
| CROSS, SENSEX | 107 | +4,357 | 2025 +1,779; 2026 +2,578 | -684 | **FAIL** |
| E03.2, SENSEX | 15 | -3,527 | 2025 +263; 2026 -3,789 | -6,072 | FAIL |
| P21, SENSEX | 7 | +161 | 2025 -187; 2026 +347 | -682 | Underpowered (7 trades) |
| E03.2, NIFTY | 33 | -5,968 | 2024 -60; 2025 -662; 2026 -5,246 | -7,492 | FAIL |
| P21, NIFTY | 21 | -4,772 | 2024 no trade; 2025 -486; 2026 -4,286 | -6,419 | FAIL |

The strict-ceiling lane gives the same five verdicts.

## All stress levels (net / without best two days)

| Book | 1 tick | 10 ticks | 20 ticks | 40 ticks | Opposite side at 20 |
|---|---|---|---|---|---|
| CROSS, SENSEX | 8,029 / 2,799 | 6,063 / 923 | 4,357 / -684 | -1,475 / -6,210 | -22,610 |
| E03.2, SENSEX | -2,957 / -5,616 | -3,227 / -5,832 | -3,527 / -6,072 | -4,126 / -6,551 | -2,739 |
| P21, SENSEX | 433 / -237 | 307 / -327 | 161 / -682 | -108 / -871 | -2,055 |
| E03.2, NIFTY | -1,911 / -3,719 | -3,342 / -5,252 | -5,968 / -7,492 | -11,035 / -12,491 | -7,051 |
| P21, NIFTY | -1,934 / -3,866 | -2,906 / -4,703 | -4,772 / -6,419 | -7,433 / -9,013 | -3,755 |

* CROSS at 20 ticks: 44 winners of 107, gross +9,958, fees 5,601, worst day
  -1,783, 26 winning and 31 losing dates. Best two: 2025-12-11 (+2,120) and
  2026-06-04 (+2,920). Same cues, cost only added to the 1-tick trades: +3,966
  at 20 ticks (-1,075 without best two); the total stays positive up to 38 ticks.
* The CROSS side beats the opposite option at every level. For E03.2 SENSEX and
  P21 NIFTY the opposite side lost less than the chosen one at 20 ticks.

## The delay had changed what was bought

Same cue and contract, 1 tick, against the saved books that filled 60 s late:

| Book | Matched trades | Saved late net | Prompt net | Late buy cheaper |
|---|---|---|---|---|
| CROSS, SENSEX | 87 | +9,170 | -4,682 | 59 of 87 (median 80 ticks) |
| E03.2, NIFTY | 25 | +3,750 | -2,912 | 23 of 25 (median 18 ticks) |
| P21, NIFTY | 18 | +2,204 | -2,364 | 16 of 18 (median 24 ticks) |

**The earlier positive E03.2 and P21 NIFTY books depended on the one-minute
delay.** At the signal minute they lose even with 1 tick. For these cues, waiting
a minute usually bought cheaper. That is in effect a different, delayed-entry
rule, seen only on exposed data. It is not adopted or re-tested here.

## What the CROSS profit rests on (post-hoc explanation)

Written after the results; it changes no verdict
([receipt](posthoc-entry.json)). CROSS at 20 ticks:

| Prompt trades, by what the late book did | Trades | Net |
|---|---|---|
| Late book held the same trade | 87 | -8,027 |
| Late book tried and could not fill | 18 | **+11,721** |
| Late book never tried | 2 | +663 |

In all 18, the next minute opened above the old 8% buy ceiling. Their options
rose a median 14% from open to close of the very minute bought; 15 won. So the
whole profit comes from options that jumped right after the signal. That is
where "I got the first trade of the minute" is least safe. The prompt book did
not pick them using the future: it bought every cue. The doubt is the price.

## One-second cross-check (11 of 121 cues)

[Receipt](second-check.json). Entry side only; it cannot change a verdict.

* All 11 contracts traded at second 0. The minute open equals that first
  one-second open in 11 of 11 (bars stamped at their start: 11; at their end: 0).
* First trade at 1 second or later, against the minute open: median +1 tick, mean
  about +14, range -32 to +85. **4 of 11 were more than 20 ticks higher.**
* Highest price in the first 6 seconds: median +28 ticks, maximum +325; 8 of 11
  more than 20 ticks higher.
* Only 2 of the 18 jump trades are covered: +21 and +85 ticks at 1 second.

The sample is too small to price. It does mean **20 ticks is not a safe upper
bound** on what a real buy would have paid.

## NIFTY P21 timing

13 of its 25 cues cannot be rebuilt from stored rows. At 20 ticks the 11 trades
on checked cues made -3,171 and the 10 on unchecked cues -1,601. Both lose, so
the doubt does not change the verdict.

## Checks

| Check | Result |
|---|---|
| Fill timing in the verdict lane | every buy and sell used the minute starting at the decision (0 s) |
| CROSS cues | 121 on 57 of 63 dates, equal to the frozen list |
| Cue timing from cut raw rows | CROSS 121/121 (EN604), E03.2 57/57, P21 19/19 rebuildable ([receipt](cue-check.json)) |
| Engine, switch off | parity 24 books/256 orders; raw parity 401 chunks/158,831 packets; 6,256 saved books exact ([receipt](parity-off.json)) |
| Separate standard-library rebuild | 5,456 books, 5,702 orders, 352 summary figures: 0 mismatches; one-paisa change caught ([receipt](recompute.json)) |
| Tests | 58 engine, 6 study and 29 EN604 tests pass |
| Unsold lots | none |

## Corrections and limits

* The frozen `report()` used a wrong key for EN584's saved books. It crashed
  before writing or printing any result. [report_v2.py](report_v2.py) fixes only
  that lookup; the frozen file and all books are unchanged.
* PLAN.md did not spell out one engine behaviour in the **strict-ceiling** lane:
  if the decision-minute price is above the ceiling, the next minute may still
  fill. All 60 s buys are in that lane, none in the verdict lane.
* The new engine bytes make older freezes that hash the engine fail their file
  check. No old freeze or receipt was edited.
* This corrects EN604-614: its SENSEX CROSS "normal" and "strict" fills were both
  a minute late, so its gap did not bound a prompt fill, and its "pays only if
  you buy below the signal price" conclusion does not hold as stated. EN604-614
  files are unchanged.
* One author wrote the study and the rebuild. The validator result is in
  [CHECKPOINT.md](CHECKPOINT.md).
* No quote, order size, queue or latency evidence. No reserved or sealed date was
  priced. No download, live or paper book, push or deployment. Runtime code,
  settings and Production are unchanged.
