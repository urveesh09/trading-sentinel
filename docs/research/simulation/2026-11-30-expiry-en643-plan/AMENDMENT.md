# Amendments to PROPOSAL v2 (SHA256 f089c74f...4559b), written by the tester before any score

Dated 2026-11-30, Dev HEAD `7b2e2ba0`. The plan was not independently reviewed, so each rule was checked against the
code and the saved data before freezing. Only what could not work as written, or was ambiguous, is changed here.
None of this reads a score. Nothing below changes a gate, a threshold or a seed that the plan fixed.

## A1. Lane B2 cannot run as written; the smallest fix (EN644 now, EN646 later)

Plan: "B2 = delay 60.25 s (open of bar T+120)". Checked in `expiry_replay/bar_replay.py`:

* `simulate` refuses it: with the study calendar (flat 15:12, last sale 15:14) the sale window is 120 s and the
  engine needs `delay + 60 s <= 120 s`; 60.25 + 60 = 120.25 s, so it raises "Bar liquidation needs arrival and
  next-open headroom".
* `Settings.delay` applies to **every** order, sales included, so a 60.25 s delay would also hold every stop and
  target one more minute. That is a different thing from "wait a minute before buying".

**Fix (study-level wrapper, no engine change).** B2 = the same cue and the same contract, re-issued one minute
later: the order is decided at T+60 with delay 0.25 s (so it fills at the open of the bar stamped T+120), exactly
like B1 but one minute later, and all its exits run from its own entry as in every lane. The contract is the one the
E03.2 picker chose at T (so A, B1 and B2 buy the same option). The limit is the picker's own 8% over the close of
that contract's bar that ended at T+60 (a fresh quote). If that contract has no traded bar ending at T+60 the order
is refused (a stale quote is not chased). This is also what EN649 would build ("placed N seconds after the decision,
with a fresh quote"). Lanes A and B1 are exactly as in the plan.

Consequence to keep in mind: in the saved books lane A also sells at the open of the bar that starts at each exit
decision and B1 sells one bar later, so "B1 minus A" money contains both a later entry and later exits. The entry
alone is `opt1` / `opt2` (A fill minus B fill, same contract). The money rows stay a description, as the plan says.

## A2. EN644 definitions made exact (before any figure)

* **Cues:** the 37 NIFTY `E03.2_RAW` clocks of EN584's frozen `benchmark-counts.json` (23 dates). The cue clock `T`
  is the decision second; bars are stamped by their start; `c0` = close of the bar stamped `T-60` (the last bar the
  cue saw), `c1` = close of the bar stamped `T`, `c2` = close of the bar stamped `T+60`.
* **`d1`, `d2`** = direction x (`c1` - `c0`) / `c0` x 10,000 and direction x (`c2` - `c0`) / `c0` x 10,000, in basis
  points, for the **index** (the engine's snapshot bars) and the **front future** (raw history rows, the nearest
  expiry on or after the date). A cue whose future bar `T` or `T-60` has no row is left out of the future figures only.
* **Option fills.** One BUY per lane is read from a lane's own audited book: the buy whose cue clock is `T`
  (A, B1: `decision = T`; B2: `decision = T+60`). Fill per unit = `premium / units` in paise (it includes the one-tick
  slippage in every lane, which cancels in a difference). `opt1` = A minus B1, `opt2` = A minus B2, positive when
  the later fill was cheaper. Rupees per lot = paise per unit x units / 100. A cue is **matched** for `opt1` when it
  has a buy in A and B1 on the same contract, for `opt2` when it has one in A and B2 on the same contract.
* **Lane proof before scoring:** `proxy_open - decision` printed for the first buys of each lane (A: 0 s, B1: 60 s,
  B2: 120 s after the cue).
* **Parity of the harness:** the A and B1 books rebuilt by this study must equal the saved books order for order
  (EN584 `E03.2_RAW|0.25|1|0|0` and prompt-fill `E032|CHOSEN|PROMPT|1`), or the run stops.
* **Decay baseline.** 20 draws per date, seed 644 (`numpy.random.default_rng(644)`, dates in order), each draw a
  distinct decision minute from 13:00 to 14:57 (the `T+120` bar must start before 15:00). The side is the direction
  of the date's first cue; on a date without a cue a random side from the same generator. The contract is E03.2's
  picker at that minute (`benchmark.choose`, nearest out-of-the-money within 200 points, 8% limit), one buy per
  simulation, lanes A, B1 and B2 exactly as above. A draw with no pickable contract, or no fill in a lane, drops out
  of that lane's comparison and is counted.
* **Routing** exactly as the plan: INDEX_DIP if the share of cues with index `d1` < 0 is at least 60% **and** the
  median `d1` < 0; OPTION_ONLY if that share is under 55%; MIXED otherwise (the 55-60% band; 60% or more strictly negative values force a negative median, so the
  plan's second condition can never change the verdict, and the tests show it). DECAY_ONLY (reported beside it): median `opt1` in rupees per lot of the
  matched cues is at most the baseline's median `opt1` in rupees per lot plus 23.60.
* **Useful size.** Ordinary least squares with an intercept of `y` = `opt1` rupees per lot on `x` = (index points
  of retrace, positive when the index goes back against the cue) x units, over matched cues. Slope `s` (rupee of
  option per rupee of index exposure, a delta-like number). If `s` > 0: size in points = 23.60 / (`s` x median
  units of the matched buys), in bp = points / median `c0` x 10,000, never below the 0.5 bp floor. If `s` is not
  positive, the floor, and that is stated. No cap is added on `s`; a slope above 1 is reported as a warning only.

## A3. EN643 uses the saved ticks

The plan lists "marks of 1 and 6 ticks". The saved books hold 1 and 3 ticks (EN584) and 1, 10, 20 and 40 ticks
(prompt-fill); no 6-tick book exists and EN643 is accounting on saved books, so it re-prices the **1-tick** books as
primary and the 3-tick (B1) and 20-tick (A) books as the stress. Nothing is re-run.

## A4. EN647 definitions made exact

* A cue "relied on a stale future" when **either** of the two front-future bars that E03.2's last condition compares
  (`b[-1]` stamped `T-60` and `b[-2]` stamped `T-120`) has no raw row or volume 0 (SENSEX front future = nearest
  expiry on or after the date). Cues: the 20 SENSEX `E03.2_RAW` clocks (13 dates) of `benchmark-counts.json`.
* "More than one cue in five" = strictly more than 20% of the cues. "Existing books stay negative" = the SENSEX
  prompt-fill book (`E032|CHOSEN|PROMPT|1`, one lot, 1 tick) has a net of zero or less. Either condition gives the
  recommendation "NIFTY only". No price is scored; the books are read for their saved net.

## A5. EN648 registration is built and tested on a synthetic day only

Nothing from the existing Nov 16-17 export or any forward date is read to tune a parameter. The registration commit
holds the rules, code and tests; the scoring of real forward days is a later run. See `EN648.md` in the study folder.

## A6. Sentences

Owner, 2026-11-30: **L1** and **R2** are authorised (used word for word as in `PROPOSAL.md` section 6). **C1X**: the
owner said to hold it and "I will allow that as well" if EN645 finds a lead. It is therefore **conditionally
authorised**: it is used only after EN645 returns LEAD_DIP or LEAD_HOLD, in the wording of section 6, and not before.
