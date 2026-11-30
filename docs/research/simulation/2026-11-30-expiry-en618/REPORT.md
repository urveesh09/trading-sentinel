# Session 2: EN618, EN619, EN620 and EN621

**No new entry works. NIFTY CROSS is closed, and the wider any-strike version
loses on both indices.** SENSEX CROSS on its original 13:00 grid is still the
only entry whose direction edge beats its cost (EN615). Research in Dev on
already-seen dates, **not validated**, nothing live.

| Family | Question | Answer |
|---|---|---|
| [EN618](EN618.md) | Does CROSS with no price limit pay on NIFTY? | **No.** 122 trades, -Rs 9,505 at 6 ticks, -Rs 4,972 even at 1 tick. Side choice worth Rs 18 a signal against a Rs 92 cost; not above random times |
| [EN619](EN619.md) | Do any-strike, two-way signals all afternoon add money? | **No.** Added trades lose: NIFTY -Rs 20,560, SENSEX -Rs 17,010 at the marks. Only 1 and 3 more afternoons traded |
| [EN620](EN620.md) | Follow the day's direction at 14:30? | Money not opened: not shown on 2021-22 (low power) |
| [EN621](EN621.md) | Futures reach the strike first? | Failed on 2019-20; money not opened |

## What it changes

* **NIFTY has no entry that picks direction.** EN629 (the 2019-22 NIFTY option
  download) needed EN618 to pass, so it does not open.
* **More signals did not help.** On both indices, the opposite option did better
  on average than the side the added signals chose, and adding them cost money.
* **SENSEX CROSS keeps its grid.** Its money is still the closed book:
  +Rs 4,357 at 20 ticks, -Rs 684 without its two best days. What is still
  untested: the price a buy gets seconds after the signal (EN626) and dates it
  was not found on (EN625).
* **EN625's conditional test (g)** needed a SENSEX EN619 lead, so it will not be
  opened. Test (h) still depends on EN627.

## Checks

Before the freeze: the lattice matched `cross608` when limited to CROSS13's
contracts and the planner's count script without the availability test; the new
money wiring reproduced all 504 saved SENSEX CROSS books; cutting or randomising
later raw rows changed no cue or contract; a second cue implementation matched
827 rows. Both families were frozen before either score. After each score, a
separate rebuild from raw rows found **0 mismatches**. Its frozen version
stopped on one definition (whether a refused 40-tick order counts as
"attempted"); [check618_v2.py](check618_v2.py) changes only that, and no figure
changed. Shared engine unchanged (58 tests); 20 new and 39 earlier study tests
pass.

## Owner items for later sessions

* The pasted tester message carried all four authorisation sentences. **None was
  used here** (no sealed date, download or registration). Session 3's download
  uses the EN626 sentence; session 4's one opening uses the EN625 sentence.
* **EN622:** the planner recommends recording it NOT_OPENED, and EN618 now adds
  that NIFTY has no edge on the minute signal either. The message makes that the
  owner's call; without it session 3 runs it.
* EN628 counts only expiries after its registration commit, which the plan puts
  in session 5.
