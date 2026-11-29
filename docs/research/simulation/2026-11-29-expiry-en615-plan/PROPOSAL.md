# EN615–EN624: find a better entry first, on both indices

**Proposal only. Nothing here is implemented or scored.** Dev base `2b7bffc6`,
2026-11-29. Expiry sessions only, NIFTY and SENSEX separate. Research, Dev only.

Owner request: focus on very good, more frequent entries now; exits later; ten
families; explain why SENSEX activity improved and NIFTY did not; **one** round of
validation. Owner goal: a trade on every expiry afternoon (13:00–15:00),
profitable by close, default source first, fallback when it is silent.

## What the evidence says (recounted for this plan)

[evidence/](evidence/) holds the scripts and cue list. The saved books were already
scored; new work here is counts and presence only. No new price was scored.

1. **Activity is solvable on both indices.** The same CROSS rule (spot crosses a
   strike, futures agree, that option rises two minutes running), with no price
   limit, fires on **57 of 63 SENSEX** and **67 of 76 NIFTY** exposed afternoons
   (121 and 133 cues). It was never ported to NIFTY without the limit, so this is
   the reason NIFTY activity did not change. NIFTY still ran E03.2/P21 only.
2. **E03.2 and P21 show no direction skill; CROSS shows some.** From the saved
   prompt-fill books (1 tick, chosen minus opposite side, half per trade):

   | Book | Direction edge per trade | Date-level t | Trades |
   |---|---|---|---|
   | SENSEX CROSS | +117 | 1.91 (2.04 at 20 ticks) | 107 |
   | SENSEX E03.2 | −35 | −0.19 | 15 |
   | NIFTY E03.2 | +6 | 0.07 | 33 |
   | NIFTY P21 | −42 | −0.38 | 21 |

   SENSEX CROSS is positive in 2025 (t 1.54) and 2026 (t 1.28). The set is exposed
   and descends from one of EN166's 80 cells, so t is optimistic.
3. **The random buyer loses about the cost, not much more.** Averaging chosen and
   opposite at 1 tick: −₹42 a trade for SENSEX CROSS and about −₹64 for NIFTY
   E03.2; fees are ₹52 and ₹50 of that. So an entry needs a direction edge above
   fees plus spread. Fees are 2.2% of premium for CROSS (₹2,424 a lot) and 3.7%
   for NIFTY E03.2's cheap OTM contracts (₹1,346). CROSS total survives to 38
   ticks with timing fixed. **The real half-spread decides whether it pays.**
4. **Adverse background.** EN166's capped, late-filled NIFTY strike approach lost
   (₹−13,204, 56 trades, gross −10,468). Every NIFTY continuation study on 1 s
   breaks lost (EN564–573). SENSEX CROSS failed its own pass rule (−₹684 without
   two best days at 20 ticks). Treat each item below as likely to fail.
5. **Unused evidence found.** 183 of 183 NIFTY weekly expiries from June 2019 to
   December 2022 have ≥190 of the 12:00–15:15 index **and** futures minutes (28,
   53, 51, 51 by year), and no expiry study used them. Their option rows are not
   same-day, so they can test **direction** only. NIFTY 2023, C1 and the reserved
   dates stay closed. One-second rows near the CROSS cue exist for 21 of 133
   NIFTY and 11 of 121 SENSEX cues (option prices within 6 s). A forward quote archive
   (Sep 10–Nov 17, 2026) has one snapshot a minute per contract: it gives real
   spreads, though its nearest snapshot is 25–59 s after a cue (14 cues hit).
   No quote price was read for this plan.

## Common contract

* ₹30,000 own cash, one shared ₹10,000 all-in daily allowance, no ₹1,250 or ₹2,500
  ticket anywhere. One lot. Expiry sessions only.
* **Entries only.** Standard management for money arms: 35% fee-net stop, +50%
  fee-net target, 480 s hold, exit request 15:12, last sale 15:14. No exit
  comparison, filter, threshold search or sizing variation. A horizon table
  (3/8/15/30 min, 15:12 mark) is reported as a diagnostic, hindsight columns
  labelled. Exits are a later round.
* **Fill:** `fill_at_decision_open=True`, delay 0, as in the prompt-fill re-test.
  It can precede a real order's arrival, and that limit is stated beside every
  result. Ticks 1, 10, 20, 40, plus the mark fixed by EN616.
* **Direction edge** for a priced cue list: (chosen net − opposite net)/2 per
  trade, t on date sums, by year. **Net** is reported beside it.
* **Clock discipline:** a cue uses only bars that ended at its decision. Each
  adapter proves it by rebuilding from truncated raw rows **and** by corrupting
  every row from the cue second on (all cues must stay identical; the check must
  contain at least one case that can fail).
* **PASS for a priced development lead** at the fixed mark: net > 0; each of 2025
  and 2026 > 0 (2024 has ≤10 cues and is reported only); net > 0 without the two
  best dates; ≥10 trades on ≥3 dates; date-level direction edge > 0. A pass is a
  lead on exposed dates and permits nothing live.
* Any family can end at its gate. A non-pass closes that rule; no rescue threshold.
  Families are not independent: report all ten and how many were scored.
* Executable freeze committed before each score; independent reconstruction of
  cues and money; one score per arm.
* **Validation: one family-validator run at the end over all ten families** (owner
  instruction, overrides the per-batch rule). Commit per family. Fix only what it
  finds, do not rerun scores to improve a result.
* Batches of at most three families per tester session, continuing from a checkpoint.

## The direction lab (shared by EN617, EN619, EN620, EN621)

* **Dates:** the 183 NIFTY expiries above, listed by a count-only roster and frozen.
  Reads only `kind in ('index','future')`, exact dates ≤ 2022-12-31, with no option
  rows and no 2023. The shared engine refuses NIFTY before 2024, so this is a
  separate read-only loader; the owner sending this plan authorises opening those
  exact index and futures minutes. It is not a claim on 2023 or C1.
* **Two halves.** A = 2019–2020 (81 dates) chooses; B = 2021–2022 (102 dates)
  confirms **once**. B is not opened until A's choice is committed.
* **Outcome:** signed futures move from the open of the bar starting at the
  decision to +480 s, divided by the same-date 30-minute futures sigma × √8 (the
  engine's `noise13` convention). Date mean first; a date is the unit.
* **Stamp guard.** 2019–22 bar stamps are unverified. Compute each result a second
  time from the bar **one minute later**. If bars were stamped at their end, the
  next open would lie inside the signal and fake continuation. A result that flips
  sign under the one-bar skip does not pass.
* **Rules, fixed here (names for the lab):** L1 = CROSS13 geometry without the
  premium test (three OTM-side strikes each way from the 13:00 anchor, each once,
  spot crossing at minute close, basis-adjusted futures agreeing); L2 = rolling
  two-way lattice (EN619); L3 = half-step placebo control (EN617, never a
  candidate); L4 = futures lead (EN621); L5 = day direction at 14:30 (EN620, only
  14:30→15:12 outcome).
* **Choice rule on A (no refinement, no threshold tuning):** L1 always goes to B.
  Of L2, L4 and L5, at most two go: the largest date t with mean > 0, also > 0 under
  the one-bar skip, ≥40 dates with a cue. Failing that, none goes.
* **Confirm on B:** date-bootstrap (10,000) one-sided p < .05/3; mean > 0 in 2021
  and in 2022; > 0 without the two best dates; > 0 under the one-bar skip.
* **Power, stated in advance:** taking a date-mean sd of 1 (an assumption to check
  on A), B detects a true mean of .25 with about 60–65% power and .30 with about
  80%. Smaller edges will be missed; a miss means *not shown*.
* A B pass qualifies a **direction** rule on an unseen panel. It is not money.

## Families

### EN615 — Scorecard for any entry, and what a random buy costs

* **Question:** how much direction edge must an entry have, and does CROSS have it?
* **Mechanism:** replaces "total rupees on one exit" with edge versus cost, for every
  later family. Not a strategy.
* **Nearest:** EN608 (opposite arm), EN585, EN603. Difference: date-level
  direction edge, random-time null and horizon table on identical books.
* **Work:** (a) reproduce the table above to the rupee; (b) random-time null:
  for each cue list, 200 seeded draws from eligible minutes **of the same date,
  same half-hour and same option moneyness**, random side; (c) horizon table.
* **Support:** the five saved books. Any cue list added later uses the same code.
* **Falsified if:** CROSS is not above its null in both 2025 and 2026.
* **Deliverable:** table and code; no pass/fail money.

### EN616 — What the spread really is (fixes the pass mark)

* **Question:** how many ticks does a buyer really give up, per index?
* **Mechanism:** measured cost replaces the arbitrary 20. NIFTY 20 ticks is ₹1 on a
  ₹37 option (2.7% each way); SENSEX 20 ticks is 0.8% on ₹121.
* **Nearest:** EN18/EN25 (fill rate), EN584 quotes unused. Data: forward-panel
  snapshots for exactly the dates in `2026-11-17-expiry-en/archive.py`; **no other
  folder** (Nov 19, 23 and later remain closed). Read bid/ask only, 13:00–15:00,
  contracts within one strike of spot.
* **Gate:** ≥200 snapshots on ≥5 dates per index, quoted both sides. Report
  half-spread H50/H75/H90 and by premium band, depth at best, and the 14 near-cue
  snapshots separately (too few to conclude; they are late).
* **Mark for EN618/EN619:** `ceil(H75 in ticks) + 1` per index, committed before
  their score. If the gate fails: SENSEX 20, NIFTY 6 (the same 0.8% of premium).
  Reported with 1/10/20/40 alongside. **This does not rescue or reopen the closed
  SENSEX CROSS 20-tick verdict;** the new mark applies to new arms only.
* **Limit:** a displayed spread is not a fill at the cue second; delay cost is
  separate (EN622).

### EN617 — Is it the strike, or any momentum? (direction lab)

* **Question:** does crossing a listed strike predict the next 8 minutes better than
  crossing a half-strike level?
* **Mechanism:** strikes near expiry concentrate gamma/hedging. If the effect is
  plain momentum, half-steps show it too and CROSS has no special reason.
* **Nearest:** EN166 (structure), EN33/EN38 (leads), EN564–573 (1 s breaks lost).
  Difference: placebo levels, unseen 2019–22 index minutes, minute geometry.
* **Contrasts:** L1 on B (primary); strike minus half-step (L3) per date, two-sided
  95% date-bootstrap interval, reported for A then B.
* **Diagnostics on exposed dates (no selection):** L1 index-only on 76 NIFTY and
  63 SENSEX dates, with and without the premium test, so the premium's role is
  visible. Counts already known: without premium SENSEX 337, NIFTY 256 cues.
* **Falsified if:** L1 fails B. Then the NIFTY index-only direction claim is closed.
  SENSEX (with its premium test) is not decided by a NIFTY lab.

### EN618 — NIFTY CROSS, no limit, priced once

* **Question:** does the unmodified SENSEX rule pay on NIFTY at its own strikes?
* **Mechanism:** same structure, ATM contract (median mark ₹37), prompt fill; tests
  the direct NIFTY transfer of the one source that showed direction skill.
* **Nearest:** EN166 (**lost**: capped at ₹1,250, late fills, cheap OTM; closest
  adverse evidence), EN608 (SENSEX). Effective difference: no cap, prompt fill.
* **Cues:** 133 on 67 dates (2024: 10; 2025: 39; 2026: 84), exactly `cross608.events`
  with the SENSEX settings (noise 0, two premium rises). Tester first reports
  how many lie within the old ₹1,250 reserve; if ≥95 of the 133 fall inside, it
  is the EN166 population and is declared ALIAS_REUSE, not scored.
* **Contrasts:** chosen; opposite; random-time null (EN615). Nothing else.
* **Falsified if:** it fails the PASS rule. Then NIFTY uses no CROSS. No year/hour/side
  rescue, no added filter.

### EN619 — Rolling two-way lattice (the activity family)

* **Question:** do cues the 13:00 grid cannot see earn their cost?
* **Mechanism:** CROSS watches three strikes each side of the 13:00 spot, each once, and
  never a call after a fall or a put after a rise. A trend afternoon runs out of
  strikes; a reversal afternoon has no cue. Lattice = any listed strike, up-cross →
  CE, down-cross → PE, each (strike, side) once, same futures and two-rise premium
  test.
* **Nearest:** EN553 (rolling menus lost, 1 s received-depth reactive entries; different
  signal), EN608. Counts: SENSEX 238 cues/60 dates; NIFTY 191/68 (baseline 121/57,
  133/67).
* **Contrasts:** lattice vs CROSS13 as separate books; **incremental cues** (lattice
  minus CROSS13) judged alone; classes fixed at signal time: FIRST, CASCADE
  (previous cross same direction within 30 min, no opposite cross between), RECROSS
  (crosses a strike already crossed the other way today). Classes are reported,
  never chosen afterwards.
* **Gate:** SENSEX incremental ≥40 trades on ≥20 dates (counts suggest ≈117 extra
  cues before overlap limits); NIFTY incremental (cues not already in CROSS13) ≥20 trades.
* **Lead requires:** the common PASS rule **and** incremental net > 0. Dates added
  and drawdown reported. L2 in the lab is the fresh-date counterpart; a priced pass
  without an L2 sign in the lab (NIFTY only) is flagged.
* **Falsified if:** incremental net ≤ 0 at the mark; keep the baseline grid.

### EN620 — A trade every afternoon: day direction at 14:30

* **Question:** does the day's move so far continue into the close on expiry?
* **Mechanism:** hedging flow and rebalancing near the close; unconditional, so it
  fires once every afternoon (the owner's coverage goal). Sources for design:
  Gao, Han, Li & Zhou (2018) and Baltussen et al. (2021); both are broad-market
  equity evidence and need not transfer to expiry.
* **Nearest:** EN23 (last-half-hour momentum: +2,815/−3,049/−1,176, **failed**),
  EN598, S1 (EN575/EN582 direction weak). New: 183 unseen dates, direction only.
* **Rule:** at 14:30, side = sign(close 14:30 / open 09:15). No threshold. Lab outcome
  14:30→15:12 (registered), in sigma × √42. **Money opens only after a B pass.**
* **Falsified if:** it fails A or B. Expected to fail.

### EN621 — Enter earlier: futures cross the strike first

* **Question:** does the basis-adjusted future crossing a strike before spot lead a
  better entry than waiting for spot?
* **Mechanism:** reduces chasing. CROSS buys after spot closes through the strike;
  the matched late-fill table shows price often backs off after the cue.
* **Nearest:** EN33 (real lead, lost money), EN38 (one-index pass), EN78 (basis repair
  mostly mean-reverts), EN24. Adverse on balance; new premise: level-specific,
  fresh dates.
* **Rule (L4):** futures − median(basis of prior 10 bars) crosses K at a minute close;
  spot has not crossed. Level set L2. Decision at that close; **no option test**.
* **Contrasts:** lead count; minutes from lead to spot cross; signed move; "lead then
  spot crosses within 5 min" as a *hindsight* diagnostic only.
* **Money:** only after a B pass, priced on exposed dates with the two-rise premium
  test and the contract at K. ≥40 dates with cues needed.
* **Falsified if:** A/B fail or leads resolve back more often than through.

### EN622 — Act at the second, not at the minute close

* **Question:** how much of the move is gone by the minute close, and is an early cross
  as reliable?
* **Mechanism:** a crossing can occur up to 60 s before CROSS decides. Earlier decision
  may mean a better price or a false cross; the difference is measurable.
* **Nearest:** EN504 (blocked, Nov 17 only), EN562, EN597 (polling found nothing new
  for a different signal). Data: index one-second on exposed 2026 NIFTY dates and
  EN582's SENSEX cue dates. Count first; C1 and reserved dates blocked.
* **Rules:** HOLD10 (spot above/below K for 10 consecutive traded seconds) and HOLD30,
  no premium test; CROSS13 level set.
* **Measure (direction only):** seconds earlier than the CROSS decision, index points
  given up, share of holds that fail before the minute close, signed 480 s move of
  each. **Money DATA_BLOCKED** unless option 1 s rows cover ≥60 cues on ≥20 dates in
  the first 6 s (today 21 NIFTY, 11 SENSEX).
* **Owner choice (not part of the run):** a narrow Breeze availability check for the
  missing cue contracts, through the existing download skill, opens the money stage.
  Recommended **after** EN616–618, so nothing is bought for a dead rule. Trade
  rows are still not offers.
* **Falsified if:** early holds fail before minute close more than the extra points
  pay for (reported by date).

### EN623 — When is an option cheap? (direction-neutral)

* **Question:** are there minutes when buying either side costs less than fees plus
  spread, whatever the direction?
* **Mechanism:** entry *timing* is worth nothing if options are fairly priced; if a
  low implied-versus-realised ratio precedes larger moves, any direction source
  gains. This is a map over thousands of minutes, not a filter on 121 cues.
* **Nearest:** EN36 (cheap gamma cut bad years and removed the hero), EN399
  (blocked support), EN428 (NIFTY ATM variance lost; pair gate not opened).
  Different: all 13:00–15:00 ATM minutes on 139 exposed dates, both sides.
* **Rule:** ratio = ATM CE+PE close / (spot × 30-min realised sigma × √minutes left).
  Terciles fixed on 2024–25 by index and half-hour; measure prompt 8 and 30 min
  average of CE and PE net return at the EN616 mark.
* **Support:** dates are the unit, minutes are not independent; confirm on 2026 only.
* **PASS:** lowest tercile beats the other two in 2026, date-bootstrap p < .05/2,
  same sign in **both** indices. A pass becomes a candidate gate for a **future**
  proposal on new dates; it is not applied to CROSS here.
* **Falsified if:** it does not repeat in 2026 in both indices.

### EN624 — Default plus fallback, and the forward lock

* **Question:** can one account cover every afternoon without the fallback hurting the
  default, and how will new dates judge it?
* **Opens only if** ≥1 source passes its own family gate (EN618/619, or a priced
  EN620/621). Otherwise (A) is NOT_OPENED; (B) still runs.
* **A. Assembly.** Default = the surviving source with the largest date-level
  direction edge at the mark; fallback = the next one. **Causal routing:** the
  fallback may trade only from 14:00 and only if the default has had no cue so far that
  afternoon. One account, one position at a time, ₹10k day. Report default and fallback
  trades separately, displaced default trades, afternoons with a trade (target
  ≥90%, an activity figure and not a pass condition), and the combined book against
  the default alone at the mark. Combined must beat default and keep positive without
  two best dates.
* **B. Forward lock.** Register offline: cues for CROSS_OPEN on both indices (and any
  survivor) on every **new** expiry from the registration date; record received
  bid/ask at cue, +1 s, +3 s from existing recorder exports. No acquisition,
  export or launch by this plan; owner authorises each. Zero observations at start.
* **Nearest:** EN603 (fallback displaced parent buys 6 of 9), EN593/EN610. Different:
  causal time-gated routing and survivors only.

## Order, cost and stop

Tester session 1: EN615, EN616, EN617. Session 2: EN618, EN619. Session 3: EN620,
EN621, EN622. Session 4: EN623, EN624, report, **then one validator run**.
A failed gate ends that family, not the session. Compute is minutes to a few hours,
no download. Rollback: new folder only; engine untouched.

What either outcome changes: EN617 says whether the NIFTY mechanism is real on unseen dates; EN616
sets the true cost; EN618/619 decide activity per index; EN620 decides whether a
daily-trade rule can exist; EN622/623 say if earlier or cheaper buying helps. If
all fail, NIFTY's entry line closes and effort moves to new information (quotes).

## Not claimed

No profit is expected with confidence. A trade every afternoon is reachable; a
profitable one is not promised. Trade prints, not quotes; one lot; exposed
2024–26 dates; modelled fees; independent daily books.
