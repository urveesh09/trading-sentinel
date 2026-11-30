# EN628 and EN635: forward registration

Registered offline on 2026-11-30 with **zero observations**. Nothing is launched,
exported, downloaded or traded by this file. It fixes the rules before any counted
expiry exists. Machine-readable copy with input hashes:
[registration628.json](registration628.json). Rules: EN625-plan C12 and C13,
EN630-plan C9, C10 and C11.

## What counts

* NIFTY and SENSEX expiry sessions **dated after this commit's date (IST)**, until
  2027-04-30. The first are NIFTY 2026-12-01 and SENSEX 2026-12-03 unless the
  exchange moves them.
* Quotes come from that day's **TR01 recorder export, which the owner makes within
  35 days**. A date without it is `NO_RECEIVED_QUOTES` and is not scored.
* Signals come from that day's Breeze one-minute index, front future and
  same-expiry options, 13:00 index close rounded to the strike step, plus or minus
  10 strikes. No one-second rows.
* From 2026-12-07 expiring index contracts close at 15:30. The 15:12 exit request
  and the 15:14 last sale stay unchanged.

## Orders at received quotes (every arm, both sides)

* One lot at the dated lot size; engine fee function at dated rates; at most
  Rs 10,000 all-in per buy; no Rs 1,250 or Rs 2,500 ticket.
* **Buy.** Decided at the signal's minute close T. It arrives at T+3 s and fills at
  the first received packet with T+3 <= receipt < T+60 whose best ask has at least
  one lot **and** is at or below the ceiling: 8% above that contract's
  signal-minute close, floored to the tick. Price is that ask, with no extra ticks.
  Otherwise unfilled, counted, adding nothing.
* **Standard exit.** On each received packet after the fill, value the lot at the
  best bid (size at least one lot), net of fees. Stop at -35% of premium paid;
  target at +50%; time at fill + 480 s; flat request 15:12:00. The sale fills at
  the first packet at or after the trigger + 3 s with a best bid of at least one lot.
  With no sale by 15:14:00 it is `UNRESOLVED` and counts as losing the premium and
  the buy fee.
* **Pair.** A signal where both the chosen and the opposite buy filled.

## Arms

| Arm | Index | Signal | Contract bought | Exit | Can it CONTINUE? |
|---|---|---|---|---|---|
| S-A | SENSEX | CROSS13 | The signal's strike and side | Standard | Only if EN625's primary **passes** (PLAN.md D6) |
| S-B | SENSEX | S-A's | One strike in the money | Standard | Only if EN625 passes **and** EN630 test (i) is not rejected or unopened |
| S-C | SENSEX | S-A's | S-A's | Sold at fill + 900 s or 15:12; 100% stop, no target | Only if EN625 passes **and** EN634's older-date 15-minute total is above zero |
| N-A | NIFTY | E03.2 | Nearest out-of-the-money within 200 points | Standard | No: reference arm |
| N-B | NIFTY | N-A's | N-A's | Sold at fill + 1800 s or 15:12; 100% stop, no target | No: control (C11) |
| N-C | NIFTY | CROSS13 | The signal's strike and side | Standard | No: EN628 control (EN618 failed) |

* **CROSS13** is `cross608.events(tape, settings, spec, ceiling=None)` with
  approach noise 0 and premium confirmation 2: six strikes from the 13:00 anchor
  (three each way), decisions 13:01-14:59, the contract is the signal's strike
  and right.
* **E03.2** is `forward628.e032_clocks`: the saved `signal` function of
  `python-engine/expiry_e02.py` on the last 12 completed minute bars, 13:00-14:59.
  It reproduces the saved clocks on all 43 exposed 2026 NIFTY dates
  ([forward628-parity.json](forward628-parity.json): 17 cues on 11 dates; the same
  rows one minute late change every one of those 11 dates).
* **Opposite side.** S-A, S-C and N-C: same strike, other right. S-B: the mirrored
  in-the-money option (PE at K+100 for an up signal, CE at K-100 for a down one).
  N-A and N-B: the same contract rule with the direction reversed.
* **S-C's switch** passes about half the time even with no effect (C8). Turning it
  on is not evidence.
* **Not registered:** S-D (EN632 is NOT_OPENED) and S-E (EN631 is NOT_OPENED).
  S-F and N-F can join only in the commit that freezes EN623, and count only
  expiries after that commit.

## Random-time control

For S-A, N-A and N-C on each date: EN615's draw, 20 replicates, seed = the date as
YYYYMMDD. Same half-hour, same moneyness, random side, fresh bar. Same
received-quote rules. Reported only.

## Judging

* **Stop** an arm at once when its cumulative isolated chosen net is at or below
  -Rs 10,000. Checked after each recorded expiry. It never changes a rule.
* **Review** on the first date with at least 20 recorded expiries **and** 30 pairs
  for that index and arm, or on 2027-04-30. Nothing else is read before that.
* **CONTINUE** needs isolated chosen net above zero, and above zero without its two
  best dates. Only eligible arms can get it. CONTINUE means *keep recording*; it
  qualifies nothing.
* **INSUFFICIENT:** an arm without both 20 expiries and 30 pairs by 2027-04-30 is
  reported and is not judged on fewer dates. N-A and N-B are expected to end this
  way (E03.2 made 37 signals on 23 of 76 NIFTY dates).
* S-C is also reported paired against S-A, and N-B against N-A, on identical buys.
* A zero-edge arm shows net above zero at review about one time in four, and the
  -Rs 10,000 stop rarely fires. Expected false CONTINUE: 0.25 for each eligible
  arm, so at most 0.75 if all three possible arms (S-A, S-B, S-C) are eligible.
  They share signals, so they tend to pass or fail together. At 20 dates a real
  CROSS-sized edge shows net above zero about two times in three. CONTINUE
  therefore means little.
* An arm's result never changes another family's verdict.

## Not built yet

* The recording and scoring tool does not exist. It will be written when the first
  TR01 export for a counted expiry arrives, and must implement exactly the rules
  above.
* The download skill has no target for these dates. Creating one follows the
  skill's own new-target procedure; sentence 4' covers only these rows.
* Not checked: whether the live recorder captures both indices now.
