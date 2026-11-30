# EN650-EN651 amendment (tester, 2026-11-30, before any ask was read)

`PROPOSAL.md` (SHA-256 `55feec59c83210728ce6aab4c4117eb20b0ab854055a3e199b38fb8f54d51fa5`, equal to `packet.json`) was not independently reviewed. Writing the code
against it showed the places below where a rule cannot run as written, or does not say enough to run. Each is the smallest fix, made before any quote record, ask or
option price was read. Only index and front-future minute rows (the burst recount and the cue parity) had been read when this was written. No verdict rule, threshold or
seed of the proposal changed.

## A1. A snapshot after T is stamped at T (section 4.3)

`plan()` refuses a quote stamped later than its decision time (`AHEAD`, more than 5 s). The rule takes each option's first usable snapshot with provider time in
[T, T+60 s), which is after T by construction (20-40 s). Fix: the decision time is T and each book is stamped T, as EN648 does, so `plan()` judges the book on its
price, spread, band and depth only. The real offset of the first snapshot after T is recorded for every event (`snapshot_seconds`), and ask0 is the ask a buyer meets
that many seconds after the decision, as section 4.8 already says.

## A2. CUE is E03.2's own `signal()` on D2 bars (section 4.2)

`2026-11-29-expiry-en584/benchmark.py` cannot rebuild the clocks: it only reads `E03.2_RAW` from `source-counts.json`. Those clocks were made by E03.2's `signal()`
on the minute bars (`anatomy46.e032`: every minute with 780 <= T < 900 at which the 12 bars pass; consecutive minutes are all listed). Fix: CUE is `signal()` imported
from `python-engine/expiry_e02.py`, called on the twelve D2 bars (dicts with `end`, `s`, `f`) ending at each T from 13:00 to 14:59, every pass listed. The parity
against EN584's frozen clocks on its 7 days was run before the freeze (`cue_parity650.json`): 4 cues, all clocks and sides equal. The same call gives the cues of
Nov 3 (2), Nov 9 (0) and Nov 17 (1). Cues at 14:58 or 14:59 would be listed but not measured; none exists.

## A3. Lot check (section 4.4, trap 6)

`economics43.lot_for` returns `None` for expiries after 2026-10-27 (outside its verified range), and importing the module opens other studies' data. Fix: the two pure
functions (`nifty_lot`, `lot_for`) are run from their own source text (AST). The contract's `lot_size` must equal `lot_for` on the seven days up to 2026-10-27 (65);
on 2026-11-03, 11-09 and 11-17, where it is `None`, it must equal E03.2's own `UNDERLYINGS['NIFTY']['lot']` (65), which `plan()` also enforces. The result file says which
source each check used.

## A4. Exact draw call for BASE (section 4.2)

`np.random.default_rng([650, yyyymmdd]).choice(np.arange(780, 898), size=30, replace=False)`, sorted; 780 = 13:00 and 897 = 14:57 as minutes of the day. Each draw is
measured on both sides (one CALL and one PUT pick). A draw with no eligible contract, or with a missing +60 s snapshot, is counted and left out of that day's mean.

## A5. What the verdict does where the proposal is silent (section 4.5)

* A burst is measured when its `drop60` exists and its day and side have at least one measured BASE draw. A burst without them is left out of E and counted.
* One bootstrap resample draws the 10 days with replacement (days without a measured burst count as days with none). A resample with no measured burst at all is skipped
  and counted. p is the share of the other resamples with E <= 0; the standard error is the standard deviation (n-1) of those resampled E.
* Outcome order: UNDERPOWERED first (fewer than 30 measured bursts, or measured bursts on fewer than 6 days), then ASK_DIP, SMALL_ASK_DIP, NO_ASK_DIP as written.

## A6. Snapshots and best prices (section 4.1, 4.3, 4.4)

* A usable snapshot has `depth_state` USABLE, not crossed, not locked, and at least one bid level and one ask level with a positive price and quantity.
* Best ask = the lowest displayed ask price, best bid = the highest displayed bid price. Depth that is not listed best-first is counted (`depth_not_best_first`).
* Two usable snapshots of one contract in one window: the earliest provider second; the same second: file order.
* Records whose provider time is outside 13:00:00-15:05:00 or on another day are skipped on the timestamp alone and never used. D1 future records are not used at all
  (the front future comes from D2, as in the burst rule). Provider time is the clock of `provider_timestamp_raw`; no minute label is used.

## A7. Order of work and what is frozen when

1. Burst recount (index and future minute rows only, own code): 61 bursts, 34 put, 27 call, equal to the plan day by day (`bursts650.json`).
2. CUE parity (index and future rows): equal on the 7 EN584 days (`cue_parity650.json`).
3. Synthetic gate cases (ASK_DIP, SMALL_ASK_DIP, NO_ASK_DIP, a noisy dip above the fee that is not significant, UNDERPOWERED by bursts and by days, the same-day
   same-side baseline against a pooled one), the reader and pick on an invented day, and the separate rebuild on the same invented day with seven tamper cases.
4. `freeze650.json` (hashes of the code, tests, checker, proposal, this amendment, the two parity files and the engine modules used), committed.
5. Only then: D1 quote records and the D2 option opens (`bar_drop60`, description only), the score, the separate rebuild, the result commit.

## A8. EN651 and EN648 amendment 2

No rule here needed a fix. EN648 amendment 2 (`66f93d14`, `freeze648-amend2.json`) records `book_age_s` and a fresh-books description with no rule change. EN651
changes `expiry_e02.py`, which `freeze648.json` hashes; EN651's commit therefore records a new hash and proves `signal()` and `plan()` are unchanged (see its result note).
