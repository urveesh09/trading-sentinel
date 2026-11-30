# EN630–EN635: smarter entries and exits for the one entry that picks direction

Plan only, written 2026-11-30 at `29b14aa7` (session 2 committed, nothing validated).
No family here is implemented, priced or scored. Six of the owner's fifteen slots are
used; section 8 says why the other nine are not. Expiry afternoons only, one lot,
₹30,000 wallet, one shared ₹10,000 daily allowance, no ₹1,250 or ₹2,500 ticket.
Sealed data stays closed except through the owner's sentences in section 9.

Governing order for the tester: this plan's `REVIEW_RESOLUTION.md` (after review),
then its review, then this file. The EN615 and EN625 plans keep governing their own
families; where a family here amends one of theirs (EN625's opening, EN626's
download window, EN628's registration), the amendment is stated as such.

## 1. What session 2 settled (checked against the result files)

Checked in `2026-11-30-expiry-en618/results618.json` and `results619.json`:

| Claim | File value | Verdict |
|---|---|---|
| NIFTY CROSS at 6 ticks −₹9,505, 122 trades | book CROSS13, NIFTY, chosen, 6: net −950,508 paise | true |
| SENSEX CROSS at 20 ticks +₹4,357, −₹684 without two best | 435,693 / −68,366 paise | true |
| Lattice NIFTY −₹29,138, SENSEX −₹3,783 | −2,913,841 / −378,294 | true |
| Added-only NIFTY −₹20,560, SENSEX −₹17,010 | −2,055,961 / −1,701,050 | true |
| NIFTY added signals, opposite side +₹10,706 at 6 ticks | book INCR, NIFTY, opposite, 6: +1,070,625 | true, post hoc |

So: NIFTY CROSS is closed (EN618), more signals lose (EN619), EN629 cannot open,
EN625's test (g) is NOT_OPENED for good, and SENSEX CROSS on its 13:00 grid is still
the only entry whose direction edge beats its cost (EN615: ₹124 against ₹76 at 20
ticks, t 2.08). Its money on its own dates is +₹4,357 (date t 0.67).

## 2. The owner's questions, answered from the files

**"We have a more active strategy than E03.2 or P21?"** On SENSEX, yes in activity:
CROSS signals 121 times on 57 of 63 afternoons; E03.2 had 18 signals on 12 and P21 7
on 6 (EN615 cue rows). It is also the only one that picks direction better than its
cost. It is not yet a working strategy: +₹4,357 on 107 trades, −₹684 without its two
best days, measured on the dates it was found on. On NIFTY, no: CROSS signals as
often but loses, and E03.2 and P21 sit in the middle of random timing.

**"Now we just improve entry timing and exit timing?"** Half right.

* *Exits* (proven, `evidence/exits630.json`, from EN615's saved rows): on identical
  SENSEX CROSS buys, selling after 15 minutes instead of the standard exit adds
  ₹12,468 over 121 buys, but it is better on only 46% of afternoons (date t 0.67) and
  −₹6,786 without its two best days. Proving an exit change of that size needs about
  770 afternoons; there are 57, or 99 with EN625. Very quick exits are reliably
  worse: selling after 3 minutes loses ₹130 a buy against the standard exit (t −2.45,
  worse in 2025 and 2026, on 61% of afternoons).
* *Entry timing* has been tried many ways and lost: fixed delays and two-phase
  waiting (EN604–607), pullbacks and reclaims (EN89, EN249, EN283, EN555–560),
  one-second range breaks (EN564–573). What is still open is the *price* a real order
  pays seconds after the signal (EN626), the *contract* bought (EN630) and whether the
  edge holds on other dates (EN625).

**"Sideways days need one-second data; trending days are fine on minutes?"** The
mechanism is reasonable, the evidence is against it for a buyer so far:

* On sideways afternoons the index re-crosses strikes. Those added signals lost on
  both indices (EN619); on NIFTY the opposite option won, but on 2019–20 index data
  afternoon re-crosses do **not** reverse (−0.055 sigma, t −0.50, 70 dates;
  `evidence/fade630.json`). So no "fade the re-cross" rule has support.
* One-second history is thin (`evidence/seconds630.json`): 2–3 option contracts a day
  on 75 NIFTY and 62 SENSEX exposed afternoons, a full chain on one NIFTY day, SENSEX
  index seconds on 3 full and 5 partial days. Second-level sideways strategies cannot
  be tested broadly on history. They can be measured around CROSS's own signals with
  a small download (EN631, EN632), and forward on the recorder (EN635).
* A buyer on a sideways afternoon mostly pays decay. Whether some minutes make options
  cheap enough to pay without direction is EN623 (already queued); EN633 tests the
  trade that follows if it passes.

## 3. Beliefs

* **Died:** NIFTY CROSS; more signals means more money; the EN629 download path; a
  NIFTY re-cross fade worth a 5,400-request download.
* **Weakened:** "better exits will fix it" (exit gains sit in a few days); "second
  data will find sideways trades" (history too thin, quick exits lose on minutes).
* **Strengthened:** SENSEX CROSS's original grid is the one candidate; new dates and
  forward recording are the evidence that can still move a verdict.

## 4. Biggest reason there is no money yet

No NIFTY entry picks direction (EN615, EN618). The SENSEX entry that does is measured
only on the dates it was chosen from, its money is not significant there (₹101 a day
against a ₹1,140 day-to-day swing, t 0.67), nobody knows the price a real order pays
seconds later, and the exit cannot be tuned on 57 afternoons because longer holds
swing by ₹2,451 a day.

## 5. Insights

1. **Exits change which days win, not reliably how much** (proven on exposed rows).
   15-minute exit: +₹103 a buy, date sd ₹2,451, t 0.67; 8-minute time-only: +₹16, t
   0.69; 30-minute: −₹150, t −1.01. An exit is a risk choice until hundreds of
   afternoons exist.
2. **Do not exit inside the first few minutes** (proven on exposed rows). The 3-minute
   exit is worse on 61% of afternoons, t −2.45, both years. CROSS's edge needs 8–15
   minutes to appear (edge +11 at 3 minutes, +149 at 8, +206 at 15).
3. **One-second history cannot test sideways strategies** (proven counts): 2–3
   contracts a day, not a chain; SENSEX index seconds on 3 full days.
4. **The NIFTY re-cross fade is not supported outside the dates it was seen on**
   (proven from saved A rows): 2019–20 afternoon re-crosses −0.055, t −0.50; 2019
   +0.10, 2020 −0.13. L2's negative mean came from 2019's non-re-cross cues.
5. **NIFTY signals show edge only at 30-minute holds** (likely, weak): E03.2 +274 a
   buy against its standard exit (t 1.12), P21 +313 (t 0.84), NIFTY CROSS edge +173 at
   30 minutes (t 1.06). Overlapping cues, mostly 2025. It earns a forward arm only.
6. **The forward clock is the scarcest thing** (proven arithmetic): two expiries a
   week; EN628 counts only expiries after its registration commit, which the last plan
   put in session 5; only one recorder export exists (`tr01-export-20261118`, Nov
   16–17). Each week the registration comes earlier adds two expiries.
7. **An in-the-money contract should turn more of CROSS's edge into money** (guess):
   more direction per rupee of decay and fees. It helps only if the edge is real.

## 6. Common contract

* **One opening of the 42 older SENSEX dates** (EN625, sentence 1′). Everything that
  reads them is in EN625's freeze before the create-only opening marker (EN625 plan
  C15). Fixed order after the primary (α .05 one-sided): (h) EN627 at .025 if EN627
  passed its gate; (i) EN630 at .025, or .0125 if (j) is active; (j) EN633 at .0125
  only if EN623 passed. Family-wise at most about .10. (g) is NOT_OPENED for good
  (EN619). A pass of (h), (i) or (j) when the primary is REJECTED is LEAD_ONLY.
  EN634 reads the same rows as description and carries no α.
* **Isolated buys and paired comparisons.** Every expression or exit question compares
  on identical cues, each bought alone (EN615 C8 style), dates as the unit (t on date
  sums, one-sided, plus a 10,000-draw date bootstrap, seed 630).
* **Marks.** M = EN626's mark (max(20, ceil(A3)), cap 40) on SENSEX; NIFTY 6.
  Reported also at 1 and 40 ticks. Prompt-fill lane, `fill_at_decision_open=True`,
  EN615 fee function, NORMALIZED_LOT_20 on the older dates, dated lots elsewhere.
* **No rescue.** No year, hour, side, strike, threshold or group cut becomes a rule.
  Descriptions on exposed dates cannot pass anything; they can only screen an arm for
  forward judging.
* **Forward arms** are frozen in one registration commit with EN628 (EN635) and judged
  by EN625-plan C13. CONTINUE means "keep recording", never "qualified".

## 7. Families

### EN630 — Buy CROSS one strike in the money

* **Question:** on identical SENSEX CROSS cues, does buying the option one strike in
  the money earn more than the cue's own option?
* **Why:** CROSS's cost (₹76 a buy at 20 ticks: about ₹53 fees plus decay and marks)
  is paid per lot whatever the delta. An ITM option carries more direction per rupee
  of decay, so a real edge should convert better. If the edge is zero, ITM loses
  more.
* **Nearest priors:** EN558 (ATM/ITM added premium, not return, on a source without
  edge), EN421–445 (higher-delta choices still lost), EN486–500 (alternate strike
  routes lost). **Difference:** the only source with a measured direction edge,
  identical cues, one registered contract, tested once on dates it was not found on.
* **Rule:** up cue at K (CE) → CE at K−100; down cue at K (PE) → PE at K+100. Same
  decision time, prompt fill, buy ceiling 8% over that contract's signal-minute close,
  standard management (35% fee-net stop, +50% target, 480 s, exit request 15:12, last
  sale 15:14). Opposite for its edge: the other right at the mirrored strike. ITM mark
  = M + D, where D = ceil of the median ITM-minus-ATM quoted spread in ticks, 13:00–
  15:00, on EN616's 19 quote days, floor 0, cap 20, fixed before the freeze. If
  fewer than 5 of those days quote both contracts, D = 10 and the shortfall is
  reported.
* **Data:** the ITM contract has rows at the decision and signal minutes for 119 of the
  121 committed cues (`evidence/itm630.json`). The older panel holds 41–42 contracts
  (±10 strikes) a date.
* **Stage 1 (exposed 57 dates, session 5, report only):** paired d = ITM net − cue
  contract net per cue at the marks; date sd of d; ITM edge and cost; power at half the
  exposed d. It cannot pass and cannot change the rule.
* **Stage 2, test (i) in EN625's opening:** PASS = one-sided p < α_i on date sums (t
  and bootstrap both), d > 0 without the two best dates, and ITM chosen net > 0 at its
  mark. d ≤ 0 → ITM rejected for CROSS. Otherwise NOT_SHOWN.
* **Power (guess until stage 1):** +₹60 a cue at a date sd of ₹450 on 38 dates is
  about 40% at .025 and 30% at .0125; half that effect about 14% and 9%.
* **Outcomes:** PASS with the primary PASS → ITM becomes CROSS's expression candidate;
  PASS alone → LEAD_ONLY, forward arm S-B observed; fail → the cue's own contract
  stays.

### EN631 — Exits checked every second, and quick exits, on CROSS's own signals

* **Question:** (1) how far does the minute-bar engine (stop and target checked once a
  minute) misstate what the same exit earns when checked every second? (2) Do quick
  exits in the first two minutes beat the standard exit on identical buys?
* **Why:** a live order is managed by the second. The last review (C8) left EN626's
  exits fixed from minute bars. The owner's sideways-day idea is a second-level exit;
  minute history says quick exits lose (insight 2), so the second-level test should
  settle it.
* **Nearest priors:** EN571 (stall exits hurt identical buys), EN314–365 (faster
  stall on two dates), EN562 (ten-second polling), EN626 C8. **Difference:** CROSS's
  cues, every one, exits re-evaluated on one-second prints after EN626's entry.
* **Data:** EN626 phase A's download with the window lengthened from +120 s to up to
  +900 s after each cue (sentence 2′), same contracts, same cap of 260 requests. If the
  skill returns fewer seconds per request, EN631 reports the window it got; the
  standard exit needs about 495 s.
* **Rule, frozen before any one-second row is read:** entry = EN626's k = 3 s entry.
  E-MIN = the standard exit on one-minute bars from that entry. E-SEC = the same
  thresholds checked on every one-second print, sold at the next print after the
  trigger, plus M ticks. Q1 = take +10% fee-net if reached within 120 s, else E-SEC.
  Q2 = sell at the first print after 60 s. The 11 ALREADY_READ cues are reported
  separately.
* **Reported:** E-SEC − E-MIN per cue (mean, date sd, t, by year); Q1 and Q2 − E-SEC
  paired; unfilled counts.
* **Decisions:** if |mean E-SEC − E-MIN| > ₹25 a cue (a third of CROSS's ₹76 cost),
  every minute-bar CROSS figure (EN615, EN625) is reported with that exit-fidelity band.
  A Q arm screens into the forward judge (S-E) only if its paired mean > 0, > 0 in
  2025 and 2026, > 0 without the two best dates, **and** EN634's 3-minute paired total
  on the older dates is not negative. No result here is a pass; nothing here changes
  EN625's verdict or mark.

### EN632 — A resting limit at the signal's own price

* **Question:** if the buy is a limit at the signal's price for 30 seconds instead of a
  prompt order, how many cues fill, and do filled plus missed cues earn more?
* **Why:** EN626 measures what a prompt order loses to delay; a limit is the usual
  remedy, and its risk is filling mostly on the losers.
* **Nearest priors:** EN557 (tighter limit bought nothing), EN41–85 (resting fills
  overstated, then corrected), EN516–552 (one-tick reactive trading lost).
  **Difference:** CROSS's cues, a trade-through fill test on one-second prints, missed
  cues counted.
* **Rule:** at decision T, limit L = the cue contract's signal-minute close. Live from
  T+1 s to T+30 s. Filled only if a one-second print trades at or below L − 1 tick;
  fill price L, no entry mark. Exit E-SEC with M on the sale. Unfilled = no trade.
* **Reported:** fill rate; the limit book (missed = 0) against the prompt book (EN626 k
  = 3 entry, E-SEC exit) on the same cues; prompt net of missed against filled cues.
* **Screen to forward (S-D):** fill rate ≥ 60%, limit total ≥ prompt total overall,
  in 2025, in 2026 and without the two best dates. Not a historical pass. NOT_OPENED
  if EN626 returns DATA_MISMATCH.

### EN633 — The cheap-minute straddle (opens only if EN623 passes)

* **Question:** on afternoons where EN623's ratio says options are cheap, does buying
  both ATM options earn money on dates EN623 never saw?
* **Why:** the buyer's version of the owner's sideways idea: no direction needed if
  options are priced below the move that follows.
* **Nearest priors:** EN17/EN51/EN52/EN59 bought pairs (decay came before the move),
  EN36 (cheap gamma), EN428 (NIFTY ATM variance lost), unconditional straddles (do not
  repeat). **Difference:** entered only at EN623's frozen cheap state, on new dates.
* **Rule:** at the first minute 13:00–14:59 whose EN623 ratio is in EN623's frozen
  lowest SENSEX tercile for that half-hour, buy one lot of the ATM CE and PE (strike
  nearest the index close, lower on a tie), prompt fill, at most one straddle an
  afternoon, both legs sold by time at EN623's passing horizon (30 minutes if both
  passed), no stop, M per leg, EN615 fees, NORMALIZED_LOT_20.
* **Test (j) in EN625's opening, after (i):** PASS = one-sided p < .0125 on per-date
  straddle net (t and bootstrap), mean > 0 without the two best dates. The same
  afternoon's first non-cheap minute straddle is reported beside it.
* **Power:** unknown until EN623 measures the effect; at most 42 dates, fewer with a
  cheap minute.
* **Outcomes:** PASS → forward arms S-F and N-F; fail or EN623 fail → the cheap-option
  premise is closed for expiry afternoons.

### EN634 — Hold times on the 42 older SENSEX dates (description)

* **Question:** on dates CROSS was not found on, do the hold-time patterns repeat?
* **Why:** the owner wants better exits. This cannot prove one (insight 1); it decides
  which exit arms are worth judging forward.
* **Rule:** EN615's horizon code (sold only by time at 3, 8, 15 and 30 minutes and
  15:12, 100%-loss stop) on EN625's frozen cues, both sides, at 1 tick and M; paired
  difference against the standard isolated book; the combined 99-date view.
* **Decisions:** forward arm S-C (15-minute exit) is judged only if the older-date
  15-minute paired total > 0, otherwise CONTROL_ONLY. Quick-exit arms (S-E) stay
  closed if the 3-minute paired total is negative here too.
* No α, no pass; it reads the rows EN625 opens.

### EN635 — Forward arms, registered with EN628 before the next expiry

* **Question:** on every expiry after registration, do the improved arms earn more
  than the plain rules at received quotes?
* **Why:** new expiries are the only evidence that can judge exits and fills; each
  week of delay loses two.
* **Nearest priors:** EN628, EN624 part B, EN610, EN593. **Difference:** adds frozen
  arms with activation conditions in the same commit as EN628.
* **Arms (rules are their families' frozen text):** SENSEX: S-A CROSS standard (EN628's
  rule); S-B CROSS one strike ITM (EN630); S-C CROSS sold at 15 minutes (EN634); S-D
  limit entry (EN632); S-E quick exit (EN631); S-F cheap straddle (EN633). NIFTY: N-A
  E03.2 standard (reference); N-B E03.2 sold at 30 minutes (insight 5); N-F cheap
  straddle (EN633). EN628's random-time control stays. N-B = EN615's NIFTY E03.2
  cue rule, each cue bought alone at the cue's own contract, sold only by time 30
  minutes after the buy or at 15:12, with EN615's 100%-loss stop. N-F = EN633's rule
  with EN623's NIFTY tercile and NIFTY's mark. An arm whose family has not activated it
  is CONTROL_ONLY; N-B has no historical verdict and can only CONTINUE observing.
* **Judging:** EN625-plan C13 unchanged: review at ≥ 20 expiries and ≥ 30 pairs per
  index and arm, or 2027-04-30; STOP an arm at −₹10,000 cumulative isolated net;
  CONTINUE needs net > 0 and net > 0 without the two best dates at received asks
  (T+3 s) and bids. Exit arms are also reported paired against S-A or N-A on identical
  buys.
* **Power:** at 20 expiries a CROSS-sized edge shows net > 0 on about two reviews in
  three and a zero-edge arm on about one in four, so with nine arms about two false
  CONTINUEs are expected. By 2027-04-30 about 21 expiries of each index remain.
* **Preconditions:** the recorder must be capturing both indices' chains (not checked);
  the owner exports each expiry within 35 days (sentence 4′). A date without recorder
  data is NO_RECEIVED_QUOTES and not scored.

## 8. Considered and not proposed (why six, not fifteen)

| Idea | Why not |
|---|---|
| NIFTY re-cross fade on a 2019–22 option download | 2019–20 index re-crosses do not reverse (t −0.50); range fades EN13, EN32, EN244, S1 and EN569 lost or were weak; ~5,400 requests |
| Exit horizon as a pass/fail test | needs about 770 afternoons at the measured spread |
| Stall, give-back or early-profit exits as rules | stall exits hurt identical buys (EN571); early profit taking is on the do-not-repeat list; EN631 only measures |
| Deciding CROSS inside the minute on SENSEX | index seconds exist on 3 full days; the edge persists a minute (+14.2 vs +13.3 points), so speed buys little; EN622 is better NOT_OPENED |
| Skip CROSS on predicted range afternoons | a filter that cuts activity; EN623 first |
| Option selling on sideways afternoons | a different programme with margin needs (not checked against ₹30,000); SN201–SN210 sellers failed; owner's call |
| BANKNIFTY, FINNIFTY, BANKEX dates | the download skill covers NIFTY and SENSEX only; their weeklies ended; owner's scope |
| Open C1 for NIFTY | no NIFTY rule is worth the one-shot exam |
| Adds or re-entry after a CROSS winner | adds enlarged winners and losers (EN201–245); not entry quality |
| NIFTY 30-minute hold as a historic test | no fresh NIFTY dates without opening C1; forward arm N-B only |

## 9. Order and the owner's sentences

At most three families a session. Changed from the EN625 plan: EN628 moves first so
the forward clock starts; EN623 moves before EN625 because (j) depends on it.

| Session | Families | Needs |
|---|---|---|
| 3 | EN628 + EN635 registration (nothing scored), EN626 phase A | sentences 2′ and 4′ |
| 4 | EN631, EN632 (both on phase A's rows), EN627 | none |
| 5 | EN623, EN630 stage 1 (EN622: NOT_OPENED note if the owner agrees) | none |
| 6 | EN625 one opening with (h), (i), (j); EN633; EN634 | sentence 1′ |
| 7 | EN626 phase B, EN624, final report | sentence 3′ |

These **replace** the EN625 plan's sentences 1–4 (its sentence 5 is withdrawn: EN629
stays closed). If 1′ is not sent, the old sentence 1 governs and (i), (j) and EN634 are
NOT_OPENED for good on those dates. If 2′ is not sent, EN631 is limited to the first
two minutes after a cue.

1′. "I authorise opening once, for EN625, its conditional tests (h), (i) and (j), and
the EN634 description only, the SENSEX expiry-day one-minute index, front-future and
option rows from 12:00 to 15:30 of the 42 SENSEX expiries 2024-10-04 to 2025-07-22
listed in docs/research/simulation/2026-11-29-expiry-en625-plan/evidence/exposure625.json
(SHA256 6730c66d04a3f528213717c5e7bd25fb9571dc8bef02c6efd8aa885939561b5b, data request
12), accepting that they are partly exposed; no one-second rows, no other date, no
NIFTY row, no C1 or reserved date."

2′. "I authorise a Breeze download through the breeze-history-download skill only:
one-second option rows for the chosen and opposite contracts of the 121 EN615 SENSEX
CROSS cues, from 60 seconds before to up to 900 seconds after each cue, at most 260
requests, for EN626, EN631 and EN632 only."

3′. "I authorise the same one-second download, from 60 seconds before to up to 900
seconds after each cue, for the chosen and opposite contracts of EN625's frozen cues,
at most 200 requests, for EN626 phase B and EN631 only."

4′. "I register EN628 and its EN635 arms: for each NIFTY and SENSEX expiry after their
registration commit until 2027-04-30, I will export that day's TR01 recorder data
within 35 days, and I authorise downloading that day's Breeze one-minute index,
front-future and option rows (13:00 anchor plus or minus 10 strikes) through the
skill, for EN628 and EN635 only. No one-second rows."

## 10. Not claimed, not checked

* No profit is claimed. EN625's most likely result is NOT_CONFIRMED; every test here
  is weaker than that one.
* Not checked: whether the recorder is capturing both indices now; whether the skill
  returns 961 one-second candles in one request; ITM spreads (EN630 measures them);
  margin for option selling; dated SENSEX lots and fees for 2024–25 (NORMALIZED_LOT_20
  stands in).
* Exposed-row arithmetic only: `exits630.json` and `fade630.json` re-read saved,
  already-scored rows; `itm630.json` and `seconds630.json` count rows on the 139 exposed
  dates. No price was read, no sealed date was queried, nothing was downloaded.
* EN615–EN621 are not independently validated.
