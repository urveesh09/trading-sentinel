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

The table compares only trades both books held. For **CROSS the delay did not
flip the total**: the whole books at 1 tick are +9,538 late (89 trades) and
+8,029 prompt (107). The matched rows leave out the trades the late book missed.

For NIFTY every late trade is matched and the full prompt books also lose (E03.2
-1,911, P21 -1,934 at 1 tick). So **the earlier positive E03.2 and P21 NIFTY
books depended on the one-minute delay.** Waiting a minute is in effect a
different entry rule, seen only on exposed data. It is not adopted or re-tested.

## Where the CROSS profit sits (after-the-fact splits)

Written after the results; they change no verdict and identify no cause. CROSS
at 20 ticks, split two ways:

| Split by what the late book did ([receipt](posthoc-entry.json)) | Trades | Net |
|---|---|---|
| Late book held the same trade | 87 | -8,027 |
| Late book tried and could not fill | 18 | +11,721 |
| Late book never tried | 2 | +663 |

| Split by the decision-minute open against the signal close | Trades | Net |
|---|---|---|
| Opened below | 47 | +7,479 |
| Opened above | 58 | -2,870 |
| Equal | 2 | -251 |

The 18 are grouped by the **next** minute's price (all opened above the old 8%
ceiling), so they were selected by what happened afterwards: 15 won, and their
options rose a median 14% within the minute bought. That describes them. It does
not show the profit depends on jumps, and the second split points at a different
group. The prompt book itself bought every cue without using the future. (The
second split was raised by the validator and reproduced here.)

## One-second cross-check (11 of 121 cues)

[Receipt](second-check.json). Entry side only; it cannot change a verdict.

* All 11 contracts traded at second 0. The minute open equals that first
  one-second open in 11 of 11 (bars stamped at their start: 11; at their end: 0).
* First trade at 1 second or later, against the minute open: median +1 tick, mean
  about +14, range -32 to +85. **4 of 11 were more than 20 ticks higher.**
* Highest price in the first 6 seconds: median +28 ticks, maximum +325; 8 of 11
  more than 20 ticks higher.
* Two of the 18 trades the late book could not fill are covered: +21 and +85
  ticks at 1 second. One covered cue (2026-06-25) had no CROSS prompt trade.

The sample is too small to price. It does mean **20 ticks is not a safe upper
bound** on what a real buy would have paid.

## NIFTY P21 timing

13 of its 25 cues cannot be rebuilt from stored rows. At 20 ticks the 11 trades
on checked cues made -3,171 and the 10 on unchecked cues -1,601. Both lose at
20 ticks, so the doubt does not change the verdict. At 1 tick the unchecked
group made +470.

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
| **family-validator** (Claude Opus 5.5, medium, claude2, session `ecf4d11f-8fb7-42d2-9767-ab7ce89751ad`) | **PASS**. Its own rebuild matched 5,456/5,456 books. Randomly corrupting rows from the cue second on left CROSS 121/121 and E03.2 57/57 cues unchanged. All 214 CROSS verdict-lane fill bars match the raw export. No unsettled choice changes a verdict |

The validator also noted that `cue_check.py`'s hidden-minute control is weak: the
hidden minute becomes blank, so a cue vanishes almost automatically. Its
corruption test above is the stronger evidence for CROSS and E03.2; it did not
corruption-test the 12 rebuildable NIFTY P21 cues. On covered SENSEX dates,
1,298 of 1,309 minute opens matched the same minute's first one-second open.
NIFTY bar stamps still rest on EN575.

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
  you buy below the signal price" conclusion does not hold as stated. Evidence,
  after the fact: with the same prompt exits, never buying below the signal close
  costs Rs 1,258 at 1 tick (net +6,771) and Rs 1,259 at 20 ticks (net +3,098).
  It is not a pass: that can only lower the figure without the best two days.
  EN604-614 files are unchanged.
* No quote, order size, queue or latency evidence. No reserved or sealed date was
  priced. No download, live or paper book, push or deployment. Runtime code,
  settings and Production are unchanged.
