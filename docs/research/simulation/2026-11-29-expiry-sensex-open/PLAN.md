# Prompt-fill re-test: method, frozen before scoring

Owner task, 2026-11-29: re-test the same 121 SENSEX CROSS cues with a prompt
fill, same exits, no new filters; re-run E03.2 and P21 the same way; pass only
if positive at 20 ticks, in both years and without the best two days. Dev only.

All these dates were already seen. Earlier studies bought and sold 60 s after
each decision ([README](README.md)). This is a re-test on exposed data. A pass
would not be fresh evidence and would permit nothing live.

## Books

| Arm | Cues (frozen) | Contract | Opposite side |
|---|---|---|---|
| CROSS, SENSEX | 121 on 57 of 63 dates, from `cross_open.py` | the cue's strike and side | same strike, other option |
| E03.2, SENSEX | 20 (EN584) | EN584 picker: nearest OTM within 400 | same picker, direction flipped |
| P21, SENSEX | 7 (EN584; its signal is the old capped CROSS) | same picker | same |
| E03.2, NIFTY | 37 (EN584) | nearest OTM within 200 | same |
| P21, NIFTY | 25 (EN584) | same | same |

The task said to run E03.2 and P21 "the same way". EN584 saved books for them on
NIFTY only (it held SENSEX back for low sample), so both indices are run and
judged separately. P21 SENSEX has 7 cues, under the 10-trade minimum: its money
is diagnostic. NIFTY has 76 dates in 2024-2026. None is in the sealed C1 set (0
of 52). 33 are T1 dates; no T1 score of the closed S1 line is touched.

One lot. Rs 30,000 cash and one shared Rs 10,000 all-in daily allowance. No
per-ticket cap other than that allowance (no Rs 1,250 or Rs 2,500 ticket).
Cues 13:00-15:00. At most six buy attempts a day, 60 s cooldown. Every total is
a sum of separate one-day books, not one account.

## Timing checks done before scoring

* A prompt fill is only honest if the cue uses nothing from the minute it fills
  in. CROSS: EN604 `check-cross.json` rebuilt all cues from rows whose bar
  started before the cue second; 121/121 vanish when the last minute is hidden.
* E03.2 and P21 ([cue-check.json](cue-check.json), `cue_check.py`): all 57
  E03.2 cues pass the same check, as do all 7 SENSEX P21 and 12 NIFTY P21 cues.
  **13 NIFTY P21 cues cannot be rebuilt from rows** (archive only). Their
  timing is unproven and their money is also shown separately.
* Minute bars must be stamped at their start. EN582 passed this for SENSEX:
  index 510/510 minutes as start stamps (11/510 as end stamps); option closes
  favoured start stamps in 2025 (.632 vs .167) and 2026 (.757 vs .074). EN575
  passed it for NIFTY.
* With the new engine switch off, saved EN584 and EN604 books reproduce exactly
  ([parity-off.json](parity-off.json)).

## Fill rule

Engine commit `60153dcf`, `BarRules(60, N, fill_at_decision_open=True)`,
`delay=0`.

* Buy: open of the minute bar that **starts at the decision second**, rounded up
  to the tick, plus N ticks. If that bar has no trade, the next traded bar within
  60 s; otherwise no fill.
* Sale: open of the minute bar starting at the exit decision, rounded down,
  minus N ticks (next traded bar up to 15:14 if needed).
* N = 1, 10, 20 and 40 on both sides. No extra fee, no other stress.
* **This open can come slightly before a real order arrives.** It is the first
  trade of the minute. The decision uses bars that ended at that second. It is
  an optimistic timing assumption on trade prints: no quote, size or queue.

## Exits (unchanged rules)

35% fee-net stop, +50% fee-net target, 480 s from entry, 15:12 exit request
with last sale 15:14, checked on completed minute closes. The engine prices that
check with the same N ticks, so stop and target timing can move with N.

## Two choices the task did not settle

1. **The old 8% buy ceiling.** Primary lane `PROMPT`: the ceiling is judged at 1
   tick, and each extra tick raises it by one tick, so extra stress is paid and
   does not filter trades. Secondary lane `HARD_CEILING`: the stressed price
   must stay under the old ceiling. At N=1 the two are identical. Only `PROMPT`
   decides; the other lane's verdict is shown. Cash and allowance still apply.
2. **Years.** "Both years" is 2025 and 2026 for SENSEX. NIFTY also has 2024, so
   there every one of its three years must be positive.

## Verdict, fixed now

Judge each of the five arm-and-index books alone: chosen side, `PROMPT` lane,
**20 ticks**. Under 3 funded dates or 10 trades: UNDERPOWERED. Otherwise PASS
only if all three hold: total net after modeled fees above zero; every calendar
year's net above zero; total above zero without the two highest-net dates (a
no-trade date counts as zero). An unsold lot counts as losing its whole cost.
The opposite side, other tick levels, the other lane and every diagnostic below
cannot change a verdict. No new filter, threshold, date selection or rescore.

## Reported diagnostics

* All four tick levels, both lanes, both sides, by year, without the best two days.
* `fixed path`: the 1-tick trades repriced at N ticks with timing unchanged, and
  the largest whole tick count whose total stays positive.
* Same cue and contract funded both ways at 1 tick: prompt against the **saved**
  late books (EN604 CROSS both sides; EN584 NIFTY chosen side). No new late book.
* NIFTY and SENSEX P21 split by the cue timing check.
* One-second cross-check (`second_check.py`), CROSS only, for the cues whose
  contract traded in seconds 0-5 (11 of 121): minute open against the first
  one-second trade at +1 s or later and against the highest price in seconds
  0-5, in ticks; and which bar stamp the minute open matches. Entry side only.

## Checks on the results

Every book passes the engine's own audit. `recompute_pf.py` rebuilds every order
and summary with standard library code that imports no engine or study module,
and must detect a one-paisa change. Then family-validator reviews the batch.

## Commands

`check_open.py`; `promptfill.py freeze`, commit, `promptfill.py run`,
`promptfill.py report results.json`; `recompute_pf.py recompute.json`;
`second_check.py second-check.json`; `-m unittest test_promptfill`. Python and
`PYTHONPATH`: this folder first, then the EN604 checkpoint's list.

## Rollback

Dev only, nothing pushed or deployed. The engine switch is off by default; revert
commit `60153dcf` to remove it. No runtime code or setting changes.
