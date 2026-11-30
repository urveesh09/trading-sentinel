# EN625–EN629: test the one surviving entry on new dates, and price a real order

**Proposal only. Nothing here is implemented or scored.** Dev base `d574ca4a`,
2026-11-29. Planner: Claude family-planner (claude-opus-5-5). Expiry afternoons
only, NIFTY and SENSEX judged separately. Research in Dev; Production untouched.

Owner request: a trade on every expiry afternoon (13:00–15:00), NIFTY and SENSEX,
that ends the day in profit; a default strategy first and a fallback when it is
silent; better and more frequent **entries**, exits later. Ten families at most.

**Five families are proposed, not ten.** Every other candidate I found was a new
filter on dates already seen, a question the available dates cannot power, or a
repeat of a closed premise. They are listed in section 8 with the reason.

[evidence/](evidence/) holds the count scripts and their outputs. Planning work
was counts, presence and already-saved results only. No price was scored.

## 1. What EN615–EN617 settled (checked against the files)

EN618–EN624 have no files yet; nothing below uses their numbers. EN615–EN617 carry
the tester's own second rebuild only; **no validator ran** (owner's instruction).

| Family | Settled | Numbers (file) |
|---|---|---|
| EN615 scorecard | **Worked as a yardstick.** SENSEX CROSS is the only list whose direction edge beats its cost and its random-time null | Edge ₹122 vs cost ₹40 at 1 tick, 121 pairs on 57 dates, t 2.06; ₹124 vs ₹76 at 20 ticks, t 2.08; 3.5% of 200 random-time runs at or above it. NIFTY E03.2 ₹39 vs ₹64 (₹91 at 6 ticks), NIFTY P21 ₹15 vs ₹53, SENSEX E03.2 ₹4 vs ₹150: mid-null (`results615.json`) |
| EN616 spread | **Worked (measurement).** Marks stay at the floors, NIFTY 6 and SENSEX 20 ticks | Half-spread H75 1.0 / 3.5 ticks; it does not see the move between cue and order (`results616.json`) |
| EN617 lab | **Failed (closed):** NIFTY strike crossing without option prices. **Not shown:** day direction at 14:30 | L1 B (2021–22, 99 dates) −0.024, p 0.63. L5 B +0.218, t 1.36, p 0.082 vs 0.0167; 2021 +0.047, 2022 +0.400, without best two +0.091. L2 A −0.122 and L4 A −0.107, never sent to B (`a-results.json`, `b-results.json`) |
| EN618–EN624 | **Not started** | session 2 onward |

Where the report or handover and the files differ:

1. **The "60 SENSEX expiries with no option prices" is wrong for 42 of them.**
   Data request 12 (2026-11-19, 1,797 SENSEX option jobs) holds a 41–42 contract
   one-minute option panel, 12:00–15:30, on 42 SENSEX expiries from 2024-10-04 to
   2025-07-22, with index minutes 210 of 210 and front-future minutes 138–210 of
   210 on every one. Its README says these values "remain sealed pending research
   authorization", and EN564's roster labels 41 of the 42 UNKNOWN_EXPOSURE.
   24 of them were "transport" controls for EN136–EN211, including CROSS's capped
   ancestor EN166:0004 (5 trades, net −₹415). The other 18 of the 60 have no
   expiry-day option panel (17 Fridays from 2024-05-31 to 2024-09-27, and
   2024-11-22). ([presence625.json](evidence/presence625.json),
   [exposure625.json](evidence/exposure625.json))
2. "Day direction was positive in both 2021 and 2022 (+0.22)": +0.22 is the pooled
   mean; 2021 alone was +0.047.
3. Handover lead B's "46.4% zero-volume SENSEX future minutes" (EN71) does not
   match this count: on the 63 exposed SENSEX dates, 13:00–14:59, the front future
   has a bar every minute and 25.5% of them (1,925 of 7,560) have zero volume.
   The definitions differ; the point (a stale future) stands.
4. The report gives CROSS's edge t (2.08) but not its money t. From the cue rows
   in `results615.json`: the isolated chosen net at 20 ticks is ₹101 a date with a
   day-to-day spread of ₹1,140, **t 0.67** on 57 dates. The edge is ₹262 a date,
   spread ₹953. The cost side (average of both sides) is −₹161 a date, spread ₹305,
   t −4.0.

## 2. Beliefs after EN615–EN617

* **Dead:** NIFTY index geometry as a direction source on 2019–22 (L1, L2, L4); E03.2
  and P21 as direction sources (they sit in the middle of random timing).
* **Weaker:** day direction at 14:30 as a NIFTY default (not shown, and it cannot
  be powered, insight 5); "the displayed spread is the cost" (it is small; the
  delay is the unknown cost).
* **Stronger:** the cost of buying is well known and stable; SENSEX CROSS's
  direction edge is the only one above cost and above random timing, but only on
  the dates it was chosen on.
* **Unchanged:** SENSEX CROSS's exposed money verdict is FAILED (−₹684 without its
  two best days at 20 ticks). Nothing here reopens or rescues it; EN625 asks a
  different question on different dates.

## 3. The single biggest reason we are not making money

**No entry picks direction by enough to pay for itself, except one that was found
on the dates it is measured on.** A buyer who cannot tell direction loses about
the fees: ₹40–₹64 a trade at 1 tick, ₹76–₹91 at the marks (before fees about +₹13
on SENSEX cues, −₹14 on NIFTY). NIFTY's edges (E03.2 ₹39, P21 ₹15) are below their
costs (₹91, ₹84 at 6 ticks). SENSEX CROSS clears its ₹76 cost by ₹48 a trade:
₹101 a date against a ₹1,140 spread, t 0.67, on its own selection dates, and that
margin has not been checked against what a real order pays seconds after the cue
(4 of the 11 cues with one-second rows traded more than 20 ticks above the minute
open one second later; break-even is about 35–38 ticks a side).

## 4. Insights

1. **Direction is measurable on 60 dates; money is not.** (proven, from the cue
   rows) Edge t 2.08 but net t 0.67 on the same 57 dates, because the date-level
   net swings ₹1,140 while the cost side is nearly fixed (spread ₹305). Judge an
   entry by edge first; treat a money total on this many dates as a sign check.
2. **Every NIFTY minute-crossing rule leaned negative on 2019–22.** (proven as
   description) L2 A −0.122, L4 A −0.107, L3a B −0.202 (t −2.21), L1 A −0.040.
   NIFTY crossings slightly fade. This is **not** a rule: flipping the side after
   seeing it is a rescue (EN_LESSONS), and it was not registered.
3. **On SENSEX the option chain is probably the live price.** (likely) The
   futures are stale in a quarter of afternoon minutes, the premium test lifts the
   8-minute index move on SENSEX (+13.3 vs +6.0 points) and not on NIFTY (−0.040 vs
   +0.021), and studies find the more traded market tends to lead. Exposed dates
   only; EN627 and EN625 test it.
4. **CROSS's edge is probably smaller than measured.** (guess, with arithmetic)
   It is the survivor of EN166's 80 cells on the same SENSEX dates; with 80
   independent null cells the best one would reach about t 2.4 by chance. EN625 is
   the first test that can separate a real edge from that selection.
5. **Day direction cannot be confirmed on the expiry dates that exist.** (proven
   arithmetic) With a date spread of 1.59, a true +0.20 needs about 390 dates for
   80% power at one-sided .05, or 560 at .0167. NIFTY has 180 exposed lab dates and
   104 sealed ones. The handover's lead E is dropped.
6. **The data the tester and handover called missing mostly exist or are a
   download away.** (proven) The older SENSEX panel is on disk (insight above). The
   NIFTY 2019–22 option rows stop the day before each expiry because the downloader
   skipped expiry days on purpose (`breeze-history-20261029/DOWNLOAD_GUIDE.md:300`),
   so a NIFTY expiry-day option panel is a download question, not a known gap.

## 5. The pending EN618–EN624 (recommendation; the reviewed plan still governs)

* **EN618, EN619:** run as planned (session 2). They decide EN625(g) and EN629.
* **EN620, EN621:** write-ups only; money is not opened.
* **EN622:** recommend recording it NOT_OPENED. Its comparator, the L1 minute cue,
  has no NIFTY direction (closed by EN617), so measuring how many points an
  earlier decision saves cannot produce an edge. This is the owner's call.
* **EN623:** keep. A pass would need new dates for its gate; those go to the
  forward lock (EN628), because EN625 opens the older SENSEX panel first.
* **EN624:** part A as registered (it needs two non-nested passing sources, so it
  is likely NOT_OPENED). Part B is implemented as EN628, which adds a judging rule.

## 6. Common contract

* ₹30,000 own cash, one shared ₹10,000 all-in daily allowance, **no ₹1,250 or
  ₹2,500 ticket** anywhere, one lot, dated lots, the engine's modelled fees,
  expiry sessions only.
* Entries only. Standard management in every money arm: 35% fee-net stop, +50%
  fee-net target, 480 s hold, exit request 15:12, last sale 15:14. No exit
  comparison or tuning.
* Fill: `fill_at_decision_open=True`, delay 0, PROMPT lane, at the mark (NIFTY 6,
  SENSEX 20 ticks, or EN626's measured mark when higher). 1/10/20/40 ticks are
  reported beside it and cannot pass.
* **Direction edge (C8):** each cue bought alone (`score615.isolated`), chosen and
  the opposite right at the same strike; edge = mean over pairs of
  (chosen − opposite)/2; t and bootstrap on date sums; cost = minus the mean of the
  two sides. Random-time null as EN615's rule (`score615.random_intent`, `draw`).
* Clock: a cue uses only bars that ended at its decision. Every adapter passes a
  cut test and a corrupt-from-T test, each with a control that must fail.
* Freeze committed before each score; one score per arm; outputs create-only;
  a second, separate implementation rebuilds every cue and figure.
* **One opening.** The older SENSEX panel is opened once, by EN625's single run,
  for every rule registered in EN625's freeze before it. Nothing is added later.
* **Multiplicity.** At most three new-date tests in EN625 (one primary, two
  conditional) and one in EN629, each one-sided .05. With three, the chance of at
  least one false pass is about 14% if none is real. Reported with the results.

## 7. Families

### EN625 — SENSEX CROSS on 42 SENSEX expiries it was not chosen on

* **Question:** does the unmodified SENSEX CROSS rule pick direction by more than
  it costs on SENSEX expiries outside the 63 it was found on?
* **Why it could work:** it is the only entry above its cost and above random
  timing (EN615). **Why it could fail:** it survived 80 cells on those dates
  (insight 4).
* **Nearest prior:** EN166:0004 (its ancestor: ₹1,250 cap, 24-bar hold, late
  fills; on 24 of these dates 5 trades, −₹415); EN604/EN608 (SENSEX CROSS source
  tests); the prompt-fill re-test (money FAILED on exposed dates); EN615.
  **Real difference:** new dates, no cap, prompt fill, isolated C8 scoring.
* **Rule:** `cross608.events(tape, settings, spec, ceiling=None)` with exactly the
  SENSEX CROSS settings of `cross_open.py` and EN615 (approach noise 0, two premium
  rises): 13:00 anchor, three strikes each way, decisions 13:01–14:59, contract =
  the cue's strike and right. Nothing changed.
* **Data (counted):** 42 expiries 2024-10-04 to 2025-07-22. G1 = 17 dates never
  scored by an EN option rule; G2 = 25 dates (24 transport controls plus
  2024-11-14, which is also a NIFTY expiry). None is C1 or reserved. 41–42
  contracts and 8,639–8,852 option rows per date, 12:00–15:30. Lots: the engine's
  dated SENSEX lot; a date without one is dropped and counted (no assumed lot).
  Fees: the engine's fee function as in EN615, not dated broker tariffs.
* **Expected support:** at the exposed rate (121 cues on 57 of 63 dates), about
  80 cues on 38 dates. Not counted: counting needs the sealed prices.
* **Gate:** at least 30 pairs on 15 dates, else SUPPORT_BLOCKED and no verdict.
* **Primary:** C8 edge at the mark M (M = max(20, EN626's mark); 20 if EN626 does
  not run), one-sided date bootstrap, 10,000 draws, seed 625.
* **PASS (CONFIRMED_ON_NEW_DATES):** p < .05, **and** isolated chosen net at M > 0,
  **and** that net > 0 without its two best dates.
* **Fail:** edge ≤ 0 → REJECTED: the exposed edge is treated as selection and CROSS
  stops being a default candidate. Edge > 0 but a condition missed →
  NOT_CONFIRMED: no further historical CROSS test; forward lock only. No year,
  side, hour, strike, group or threshold rescue.
* **Power** (EN615's date figures, 38 dates): if the exposed edge is real, the p
  condition holds about 52% of the time and all three together about 35–40%. If the
  true edge is half, about 10–15%. If there is none, about 2–4%. A miss with edge > 0
  is weak evidence; edge ≤ 0 is strong.
* **Reported, cannot pass:** random-time null (EN615 rule, 200 replicates, seed
  625); 8-minute index points (EN617 `points617` method); L1 without the premium
  test on the same dates, and premium minus no-premium in index points on dates with
  both (95% date-bootstrap interval; does the premium test matter on new dates?);
  share of cues with a zero-volume front-future bar at the decision; G1 and G2;
  2024 and 2025; and, in a one-account book at M, the share of afternoons with a
  trade and the share ending positive (the owner's daily goal, as activity).
* **Conditional tests, registered before opening, each its own book and one-sided
  .05:** (g) EN619's SENSEX incremental-only book, only if EN619's SENSEX verdict is
  a lead under its own C6 rule; (h) EN627's U-lead, only if EN627 met its
  exploration gate. Both use this PASS rule.
* **Order:** after EN618, EN619 and EN627 are committed, and EN626 phase A if the
  owner authorised it. One run writes a create-only opening marker first and refuses
  a second run.
* **Changes next:** PASS → SENSEX CROSS is the default candidate; EN626 phase B and
  EN628 decide what a real order earns. NOT_CONFIRMED → SENSEX has no confirmed
  default; CROSS stays only in EN628. REJECTED → SENSEX entries need new
  information; EN628 keeps CROSS as a control. Nothing becomes live either way.

### EN626 — What a real order pays after a CROSS cue

* **Question:** what does a buy sent 1–10 seconds after a CROSS decision trade at,
  against the minute's first trade that every book so far assumed?
* **Why it matters:** CROSS's margin (₹48 a trade at 20 ticks) is smaller than the
  move seen on 4 of the 11 checked cues (more than 20 ticks after one second). It is
  the cost CROSS's verdict depends on; EN616 cannot see it.
* **Nearest prior:** the prompt-fill re-test's one-second check (11 cues, after the
  fact); EN616 (displayed spread); EN622 (NIFTY, money DATA_BLOCKED); EN504 (one
  date); EN562 (polling); EN18/EN25 (fill rates). **Difference:** every cue, fixed
  delays registered before any second is read, entry price only.
* **Phase A data (counted):** the 121 EN615 SENSEX CROSS cues on 57 dates (2025 40,
  2026 81). 11 already have one-second rows near the cue. Chosen and opposite
  contracts from 60 s before to 120 s after each cue make 240 windows on 210
  contract-days, one Breeze request each (180 candles, under the 1,000 limit):
  **at most 260 requests, owner-authorised, through the download skill.**
* **Rule:** for k in {0, 1, 2, 3, 5, 10} s, entry_k = high of the first one-second
  bar starting at or after T+k, rounded up to a tick; no trade in [T+k, T+30) →
  unfilled, counted. Exit second and exit price stay exactly EN615's isolated
  record; fees are recomputed by the same function. **Parity check:** the open of
  the first one-second bar at or after T equals EN615's entry within one tick on at
  least 70% of cues (one-second and minute prices agree about 77% within a tick,
  EN_LESSONS); otherwise DATA_MISMATCH and no mark is set.
* **Primary:** k = 3 s. A3 = mean over filled chosen cues of entry_3 minus EN615's
  entry, in ticks.
* **Verdict (exposed dates, description):** TRADEABLE_AT_3S if the chosen net at
  k = 3 is above zero and the edge beats the cost at k = 3; otherwise
  NOT_TRADEABLE_AT_3S. **Mark for EN625:** M = max(20, ceil(A3)).
* **Power and limits:** a measurement on 121 cues, not a significance test.
  Trades, not offers; exits not delayed; no depth claim.
* **Phase B (conditional, its own sentence):** after EN625's single run, the same
  rule on EN625's frozen cues (about 80 cues, at most 200 requests). Verdict:
  TRADEABLE_AT_3S on new dates.
* **Changes next:** NOT_TRADEABLE → CROSS's profits so far rest on a price an order
  cannot get; any forward test needs a resting-limit design (a later family).
  TRADEABLE → EN625 and EN628 use M.

### EN627 — Does the SENSEX option chain lead the SENSEX index?

* **Question:** when the option-implied SENSEX price U = K + CE − PE crosses a
  strike before the index does, does the index follow over 8 minutes by more than
  the cost?
* **Why it could work:** SENSEX futures trade in only three of four afternoon
  minutes, so options are SENSEX's live derivative price, and the more traded market
  tends to lead the cash index. The premium test may be a crude form of this lead.
  **Why it could fail:** NIFTY's futures lead (L4) was negative on 2019–20 (−0.107),
  and U from two minute closes is noisy.
* **Nearest prior:** EN621/L4 (futures lead, NIFTY, failed A); EN574
  (`expiry_replay/cp_underlying.py`, parity underlying, validated for S1); EN33/EN38
  (cross-index lead lost money); EN78 (basis repair reverts); EN166:0004's premium
  test. **Difference:** an option-implied lead on the index whose futures are stale;
  standalone cues, not a CROSS filter.
* **Rule:** decisions at minute closes 13:01–14:59. At bar i, K0 = listed strike
  nearest the index close (ties to the lower); U_i = K0 + CE close − PE close at K0,
  both legs traded in bar i, same expiry; U_(i−1) likewise at bar i−1 with its own
  K0. Lead for side d (+1 up, −1 down) at listed strike K if d(K − U_(i−1)) > 0,
  d(K − U_i) ≤ 0 and d(K − index_i) > 0. Each (K, d) once an afternoon; if several,
  the K nearest the index. Buy K, CE if d = +1, else PE; opposite = same strike,
  other right. No threshold, smoothing, futures or premium test.
* **Data:** the 63 exposed SENSEX dates (2025-07-29 to 2026-10-08) for exploration.
  Count first: cues, dates, share of decisions with both legs fresh. Not counted
  here (it needs prices; exposed, so the tester may count).
* **Exploration gate (to enter EN625(h)):** at least 40 pairs on 20 dates; isolated
  chosen net at 20 ticks > 0 (edge above cost); edge date t ≥ 1.5; above the EN615
  random-time null at 1 tick; edge > 0 in 2025 and in 2026. Added-only cues (no CROSS13
  cue with the same date, strike and side) are reported alone; if there are at least
  20 added pairs, their edge must also be > 0.
* **Power:** a rule with CROSS's per-date edge-to-noise (t 2.08 on 57 dates) passes
  t ≥ 1.5 about 60–70% of the time on 40–57 dates; a null rule passes every
  condition about 2% of the time. A miss closes the rule; no variant (smoothing,
  thresholds, other strike).
* **Causal checks:** cut and corrupt from T; a planted rule that reads U at i+1 must
  be caught.
* **Changes next:** fail → "options lead SENSEX" is not supported at minute
  resolution, and the premium test stays unexplained. Pass and EN625(h) pass → a
  second, earlier SENSEX source and a fallback candidate (EN624-A needs two
  non-nested sources; nesting with CROSS13 is checked by count).

### EN628 — Forward judge on new expiries (implements EN624 part B)

* **Question:** on every expiry after registration, what do the registered entries
  earn at received quotes, and when does the evidence say continue or stop?
* **Why:** every historical date has now been used by something; new expiries are
  the only clean evidence, and TR01's received quotes are the only real fill prices.
* **Nearest prior:** EN624-B (registration, no judging rule), EN593/EN610 (forward
  registrations with zero observations), EN584's offline forward registration.
  **Difference:** a fixed judging and kill rule, a registered 3-second latency, and
  received-quote fills.
* **Entries recorded:** SENSEX CROSS13 (no limit) on SENSEX expiries; NIFTY CROSS13
  (EN618's rule) on NIFTY expiries, as a control or as a candidate if EN618 passed;
  any survivor of EN619, EN625(h) or EN627; and a 20-replicate random-time control a
  date (EN615 rule).
* **Data:** cues from that day's Breeze minutes (downloaded the evening after, 13:00
  anchor ± 5 strikes); fills from TR01: buy at the first received ask at or after
  T+3 s, sell under standard management at received bids. A date without TR01 is
  scored on one-second prints with EN626's rule, labelled TRADE_PRINT, and reported
  apart. Zero observations now. Expected by 2027-03-31: about 18 NIFTY (Tuesdays) and
  17 SENSEX (Thursdays) expiries. TR01 keeps 35 days, so each export must be inside
  that. From 2026-12-07 expiring index contracts close at 15:30; the 15:12 exit
  request and 15:14 last sale are unchanged.
* **Judging, per index and rule:** STOP at once if the cumulative isolated chosen net
  reaches −₹10,000. Review at the first of 20 expiries with at least 30 pairs, or
  2027-04-30. CONTINUE only if edge > cost at received fills, chosen net > 0, and > 0
  without the two best dates; otherwise STOP. No change of rule, side, hour or
  threshold before the review.
* **Power:** at 20 SENSEX dates a real CROSS-sized edge gives z ≈ 1.2. This is an
  execution and sanity check, not proof. CONTINUE permits continued paper
  observation only; live money is the owner's decision.
* **Changes next:** CONTINUE → the case for paper trading CROSS on SENSEX, with a
  measured fill. STOP → the source is closed for live use.

### EN629 — A fresh NIFTY option panel, only if NIFTY CROSS passes

* **Question:** if EN618's NIFTY CROSS passes on exposed dates, does it hold on NIFTY
  expiries no EN option rule has priced?
* **Opens only if** EN618 PASSES its registered rule. EN619 NIFTY passes are flagged
  (C12) and do not open it. Otherwise NOT_OPENED, NIFTY CROSS is closed and nothing
  is downloaded.
* **Nearest prior:** EN617 (index and futures of the same dates; L1, CROSS's parent
  without the premium test, was −0.040 on A and −0.024 on B), EN166:0004 (lost on
  NIFTY), EN618. **Difference:** option prices on 2019–22 expiry afternoons, never
  downloaded (count: 183 expiries hold option rows, 0 on the expiry day).
* **Rule:** EN618's frozen rule and mark unchanged, isolated C8, all 180 roster
  dates at once (no selection half). Needs a read-only 2019–22 loader with dated
  NIFTY lots and fees (the shared engine refuses NIFTY before 2024).
* **Data:** step 1, an availability check (5 requests, one per year plus one); step 2,
  the 13:00 anchor ± 2 strikes, CE and PE (10 contracts), 12:00–15:30 one-minute,
  on 180 dates: about 1,800 requests, a day of the shared cap.
* **PASS:** p < .05; chosen net at 6 ticks > 0; > 0 without the two best dates; edge
  > 0 in 2019–20 and in 2021–22.
* **Power and prior:** about 300 cues on 150 dates; the prior is low because L1, the
  parent rule, showed nothing on these dates. Expected NOT_OPENED.
* **Changes next:** it gives a NIFTY pass a fresh test without spending C1 or NIFTY
  2023. A fail closes NIFTY CROSS for good.

## 8. Considered and not proposed

| Idea | Why not |
|---|---|
| Day direction with power (lead E) | needs about 390–560 dates (insight 5) |
| NIFTY pinning toward the largest open interest | weak evidence for liquid weekly index options; a "toward or away" sign would be chosen after looking; no fresh NIFTY dates with OI |
| NIFTY crossing fade | a side flip after seeing results (insight 2) |
| SENSEX futures-leg variants (lead B) | filters on seen dates; the freshness count is reported inside EN625 instead |
| Anatomy of the premium test (lead C) | answered on new dates by EN625's premium-vs-no-premium report |
| BANKNIFTY, FINNIFTY, BANKEX weeklies (lead G) | not the owner's indices; large download; scope is the owner's call (section 10) |
| ITM expression for CROSS | an expression test needs a confirmed edge first; after an EN625 pass |
| Exits | the owner has not opened that round |

## 9. Order and the owner's sentences

Sessions (at most three families each):

1. **Session 2 (as planned):** EN618, EN619; EN620/EN621 write-ups need no run.
2. **Session 3:** EN626 phase A (if sentence 2 is sent), EN627, EN622 (or its
   NOT_OPENED note).
3. **Session 4:** EN625 (needs sentence 1), EN626 phase B (if sentence 3), EN623.
4. **Session 5:** EN624 (part A; part B as EN628), EN628 registration, EN629
   decision; final report. Validator only if the owner asks.

Sentences, each authorising only what it names:

1. EN625: "I authorise opening once, for EN625's registered tests only, the SENSEX
   expiry-day one-minute index, front-future and option rows from 12:00 to 15:30 of
   the 42 SENSEX expiries 2024-10-04 to 2025-07-22 listed in
   docs/research/simulation/2026-11-29-expiry-en625-plan/evidence/exposure625.json
   (data request 12), accepting that they are partly exposed; no one-second rows, no
   other date, no NIFTY row, no C1 or reserved date."
2. EN626 phase A: "I authorise a Breeze download through the breeze-history-download
   skill only: one-second option rows for the chosen and opposite contracts of the
   121 EN615 SENSEX CROSS cues, from 60 seconds before to 120 seconds after each cue,
   at most 260 requests, for EN626 only."
3. EN626 phase B: "I authorise the same one-second download for the chosen and
   opposite contracts of EN625's frozen cues, at most 200 requests, for EN626 phase B
   only."
4. EN628: "I register EN628: for each NIFTY and SENSEX expiry after its registration
   commit until 2027-04-30, I will export that day's TR01 recorder data within 35
   days, and I authorise downloading that day's Breeze one-minute index, front-future
   and option rows (13:00 anchor plus or minus 5 strikes) through the skill, for
   EN628 only."
5. EN629, only if it opens: "I authorise a Breeze availability check of 5 requests,
   then a download through the skill of NIFTY expiry-day one-minute option rows,
   12:00 to 15:30, the 13:00 anchor plus or minus 2 strikes, CE and PE, on the 180
   dates of the EN617 roster, at most 1,900 requests, for EN629 only."

## 10. Not claimed and not checked

* No profit is expected with confidence. EN625's most likely result is
  NOT_CONFIRMED. A trade every afternoon is reachable (CROSS fired on 57 of 63
  SENSEX afternoons); a profitable one is not shown on either index.
* Planning touched data as follows: row and contract counts of the sealed
  request-12 panel (no price column), futures volume on the 63 exposed SENSEX dates,
  and whether option OI is above zero on five exposed dates (NIFTY yes, SENSEX zero).
* Not checked: the engine's dated SENSEX lots for October–December 2024; whether each
  date's panel holds every CROSS contract (that needs the 13:00 index, read at the
  opening); Breeze one-second availability for the 2025–26 cue contracts and NIFTY
  2019–22 expiry-day options; whether TR01 still records both indices in Production;
  whether modelled fees match dated 2024–25 charges; EN615–EN617 are not
  independently validated; no test or score was rerun.
* Owner decisions: the five sentences; EN622 NOT_OPENED or run; other weekly indices
  (not recommended now).
