# EN626, EN631 and EN632 pilot on the one-second rows already stored

**Added after the EN630 plan's runs, on the owner's instruction** (2026-11-30),
verbatim:

> "But we already have the one second data for some prior dates, right? We had
> installed it from breeze. I remember why not use those dates for the three
> families that you are not executing. I don't understand."

This amends decision D1 only: no download, same rules, applied to the rows already
stored. It is a **pilot**: no registered verdict, screen or forward arm follows,
and EN625 (already scored at mark 20) is not changed. EN630-plan C12 made EN631
and EN632 depend on the new download; this run on existing rows replaces that
condition for the pilot only. Frozen before any one-second outcome is computed.

## Sample (timestamps only)

Of the 121 exposed SENSEX CROSS signals, those whose chosen **and** opposite
contracts both have stored one-second rows with no gap over 60 s from T to
min(T + 510 s, 15:14). Counted before this file: **11 signals on 11 dates** (2025:
3, 2026: 8). The other 110 have no rows for the signal's contract.

* **Not a random sample.** They come from a 2026-11-03 download of one strike a
  day, the strike nearest the **09:15** index open (checked: all 51 exposed SENSEX
  dates in that batch). The choice used no later price, but these signals are all
  at the day's opening strike.
* **ALREADY_READ:** the prompt-fill study's one-second look had read these 11
  signals' prices up to 60 s after T.
* A one-second row counts only with valid prices and **volume above zero**.

## Common rules

One lot of 20; EN615's dated fee function; paise. "Traded" = volume above zero.
Rows are read up to min(T + 900 s, 15:14:59). A missing second is never filled.

## EN626 (EN625-plan C7, C8, C17)

* **Raw entry** = EN615's 1-tick record premium per unit less one tick (the
  minute open).
* **Parity gate:** the open of the first traded second at or after T, rounded up
  to a tick, equals the raw entry within one tick on at least 90% of these cues;
  else DATA_MISMATCH and no mark.
* For k in 0, 1, 2, 3, 5, 10: entry_k = **high** of the first traded second with
  start in [T + k, T + 30), rounded up; none = unfilled.
* **A_k** = mean over filled chosen buys of (entry_k - raw entry) in ticks.
* Exits are EN615's 20-tick isolated records, **held fixed** (sale and sale fee);
  only the buy and its fee change. Unfilled adds nothing. Reported for all 11 and
  for the signals filled at every k; edge = mean of (chosen - opposite)/2 on
  signals filled on both sides. Label APPROXIMATE_ENTRY_ONLY.
* Reported: how many entry_3 prices exceed the 8% ceiling on the signal-minute
  close.
* **No TRADEABLE verdict** (11 of 121). Pilot mark M_p = min(40, max(20,
  ceil(A_3))).

## EN631 (EN630-plan C4, C5)

* **Reproduction first:** the engine's exit rule (`bar_replay._exit`) on minute
  bars, from EN615's stored 20-tick entries, must repeat all 121 stored chosen
  nets before any one-second row is used for an outcome.
* **Entry** for every exit below: EN626's k = 3 price and fee, at that second.
* **E-MIN:** the same engine rule on minute bars from that second. Its first check
  uses the first minute bar that starts after the entry second (the bar starting
  at T is excluded). Sale at the next traded minute open, M ticks off.
* **E-SEC:** after the entry second, each traded second's close, known one second
  later, valued M ticks lower: stop at -35% and target at +50% of premium, fees
  included; time at entry + 480 s or 15:12. Sale at the next traded second's open
  at or after the trigger, M ticks off, no later than 15:14:00. No sale =
  UNRESOLVED, counted as losing premium and buy fee.
* **Q1:** E-SEC with an extra +10% fee-net target while the check time is at most
  entry + 120 s.
* **Q2:** sold by time only at the first traded second at or after entry + 60 s.
* Run at M = M_p and, if M_p differs, also at 20.
* Reported: E-SEC - E-MIN, Q1 - E-SEC and Q2 - E-SEC per signal (mean, sd, t, by
  year); |mean E-SEC - E-MIN| as a fidelity limit only. It adjusts nothing.

## EN632 (EN630-plan C6)

* L = the chosen contract's signal-minute close. Live T + 1 s to T + 30 s: filled
  at L if a traded second in that window has **low <= L - 1 tick**. No entry mark.
  Unfilled = no trade, counted as zero.
* Both books use E-SEC with M_p on the sale. Prompt book = EN631's k = 3 entry.
* Reported: fill rate; limit total vs prompt total; limit minus prompt on filled
  limit orders alone; prompt net of missed vs filled signals; paired t; the screen
  conditions, **not applied** (pilot).

## Checks

Reading rows after a trade's sale second must not change it (checked on every
trade); synthetic tests of each rule; then a separate rebuild from raw rows with
its own queries and the standard-library minute reader.
