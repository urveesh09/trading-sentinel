# EN615: scorecard for any entry (method, frozen before scoring)

Governing: C8, C18 and the common contract. A description on already-seen dates.
No money verdict and no gate. Figures are rupees after modeled fees, one lot.

## Cue lists

The five lists behind the saved prompt-fill books
(`2026-11-29-expiry-sensex-open`): SENSEX CROSS (121 no-limit cues), SENSEX
E03.2 and P21, NIFTY E03.2 and P21. Contract choice, tapes, fees and the prompt
fill are the saved study's own functions. **Opposite** means: CROSS, the same
strike with the other right; E03.2 and P21, the direction flipped.

## (a) Reproduce the planner's table

From the saved books (hashes checked against `results.json`), 1 and 20 ticks,
prompt lane: whole-book chosen and opposite totals; edge per trade = mean daily
(chosen - opposite) x dates / 2 / chosen trades, over dates where either book has
money; t on those daily differences; fee and premium per chosen trade. These
must equal the plan's figures to the rupee (edge to 1, t to 0.01) or the run stops.

## (b) Isolated purchases and direction edge (C8)

Each cue is bought alone in a fresh Rs 30,000 account with the Rs 10,000
allowance: chosen and opposite, at 1, 10, 20 and 40 ticks, plus the EN616 mark
(NIFTY 6, SENSEX 20), prompt fill, standard management (35% fee-net stop, +50%
target, 480 s, flat 15:12, last sale 15:14). Pairs are cues where both sides
fill. **Edge = mean over pairs of (chosen - opposite) / 2**; t uses date sums of
those values over dates with a pair. By year; unpaired cues counted by side.

## Random-time null (C8)

* Cues used: those whose chosen purchase reached a buy attempt.
* Moneyness: signed strikes from the spot-nearest strike at the cue (out of the
  money positive), using the index close known at the cue and Python rounding.
* For each cue and replicate: side is a fair draw; the minute is drawn uniformly
  from the minutes of the cue's half-hour (13:00-13:29, ... 14:30-14:59; the
  cue's own minute allowed) where that strike offset on that side has a fresh
  index close and a fresh traded option bar, and its 8% ceiling fits the
  allowance. No eligible minute: the cue has no purchase in that replicate
  (counted). A drawn buy that does not fill adds nothing.
* 200 replicates, `numpy.random.default_rng(615)` fresh for each list and tick
  level, cues in (date, clock) order, so each list's draws repeat at every level.
* **Above null** only if the pooled chosen net exceeds the 95th percentile of the
  replicate nets **and** the chosen net exceeds the replicate median in 2025 and
  in 2026. Anything else is "not above null". **Judged at 1 tick** (the level of
  the plan's edge table); the EN616 mark is shown beside it. The registered
  falsifier is for CROSS; other lists are shown only.
* Check: at each cue minute the null's own contract rule must return exactly the
  chosen contract and ceiling.

## (c) Horizon table (diagnostic)

The same isolated chosen and opposite purchases at 1 tick and the mark, sold
only by time: at 3, 8, 15 and 30 minutes after the filled minute, or at 15:12 if
sooner, and held to 15:12. No target; the stop is set at a 100% loss (any such
exit is counted). **Choosing a horizon from this table would be hindsight.**

## Causal checks (`causal615.py`, before the freeze; no result is read)

For every cue: remove all rows stamped at or after the cue, and separately
replace them with random rows; the chosen and opposite contract and ceiling, and
the null rule's contract at that minute, must be unchanged. Control: replacing
the bar that ended at the cue must change at least one of them.

## Checks of the figures (`check615.py`, after the run)

A second implementation from raw minute rows (the prompt-fill rebuild's replay,
no engine or study module; numpy only for the seeded draw) rebuilds every
isolated purchase, horizon sale, null draw and summary.

## Reused later

`score615.py`'s `edge`, `random_intent` and null functions are the yardstick for
EN618, EN619 and later cue lists.
