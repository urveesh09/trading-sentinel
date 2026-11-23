# EN201–EN210: exact registration (written before phase zero and before any score)

Owner request (2026-11-23): implement the ten proposed families EN201–EN210 (79 variations) and test them thoroughly. All history is already exposed, so a pass here is a **development lead for fresh evidence**, never qualification. No Production, runtime, normal F&O, live capital, broker or Telegram change. No push or deployment until the owner decides.

## Fixed base: one parent, chosen before any round-20 score

Every family modifies the same book: **EN187:0012**, the staged-addition lead from the corrected round 18 (commit `66c9686a`).

| Setting | Value |
|---|---|
| Admissions, initial management and exits | LEASE |
| Initial order | up to ₹2,500 |
| First add | at 0.5R of original-core net gain |
| Second add | at 1.0R |
| Each add | up to ₹2,500 |
| Add proof | PRICE_NET_BREAK |
| Day allowance | at most ₹10,000 and at most a third of spendable cash |
| Legacy lifetime brakes | 1,500 / 3,000 / 4,000 |
| Closed-campaign guard | 25% of allowance |
| Profit sweep | 50% |

R is the original core's filled premium plus fees and escrow. It is fixed at the fill and never reset by an addition.

This base was named by the previous round and by the forwarded proposal, so choosing it uses exposed results; that is disclosed, not hidden. The alternative gain-only base (TIME_ADD) is measured inside EN202 instead.

The engine is `engine20.py`, a hooked copy of `engine18.py`. Every new mechanism is a settings key that is OFF by default.

**Parity** (`parity20.json`) checks exact equality of complete round-18 records: every scenario, both wallets, entry+1 and sell+1.
- 14 archived round-17/18 configurations × 3 cohorts, run with their old settings.
- 14 round-20 configurations with every new key off, compared against their archived round-18 twins. Only diag20, settings copies and add_cutoff20 are stripped.

## Families and their exact mechanics

**EN201 — size against remaining loss headroom (12).**
- Grid: research allowance A ∈ {₹4,000, ₹8,000} × use ∈ {25%, 50%, 100%} × profile ∈ {INITIAL_ONLY, STAGED}.
- Profiles:
  - STAGED is the base.
  - INITIAL_ONLY is the base's UPFRONT twin: initial cap ₹7,500 and no adds. The two profiles therefore have the same maximum risk.
- Daily allowance D = min(₹10,000, spendable/3, ⌊use × (A − dd)⌋). dd is closed-equity drawdown from the running peak. D = 0 once dd ≥ A.
  - Independent sessions use D at dd = 0.
  - There is no reset, refill or forgiveness.
- Controls:
  - **LEGACY:** same profile with the legacy controller. This is the comparator and equals the archived EN187:0012 or EN187:0012:UPFRONT.
  - **WIDE:** legacy steps at 37.5% / 75% / 100% of A. At A = 4,000 this is a declared alias of LEGACY.
  - **CONSTANT:** D = use × A until dd ≥ A, which isolates continuous adjustment.
- Family check: beat WIDE on continuous wallet without more marked drawdown.
- Support: at least 20 changed funded campaigns over at least 2 years.
- The ₹8,000 allowance is a research alternative, not a live setting.

**EN202 — minimum evidence for adding (9).**
- Grid: first arm ∈ {0.25, 0.5, 1.0}R × proof ∈ {GAIN, PROGRESS, BREAK}.
- Proof definitions:
  - GAIN is the exact round-17 TIME_ADD semantics: gain alone, proof skipped.
  - PROGRESS is PRICE_NET: two consecutive rising core bids plus 3-minute favourable index and futures movement.
  - BREAK is PRICE_NET_BREAK, which adds a new 3-minute index and futures extreme.
- The second stage needs twice the arm on the same original R.
- Comparator: NO_ADD. Family checks:
  - static sizing against UPFRONT, as in round 17;
  - PROGRESS and BREAK must also beat the same-arm GAIN cell.
- Six cells equal archived round-17 configurations and are parity targets: EN187:0011/0012/0015/0016 and the two TIME_ADD controls. Only the 0.25R row is new.
- Reported separately: missed winners, avoided losers and add-tranche P&L.

**EN203 — a post-add cost cushion (6).**
- Grid: cushion ∈ {0, 0.10, 0.25}R × basis ∈ {ORDINARY, ADVERSE}.
- At the add decision, compute V(n): the campaign's immediate liquidation value after buying n lots now. Valuation:
  - every open lot and the n new lots are sold at the bar-close price under the basis slip (the lab's fill slip formula applied to the close);
  - the new lots are bought at the basis ask;
  - every buy and sell fee is included.
- Requirement: V(n) ≥ F + cushion × R.
  - F is the highest ARMED campaign net floor: the lease floor15 that CAMPAIGN_FLOOR17 enforces, or the EN209/EN210 aggregate floor.
  - When no net floor is armed, F = 0 (break-even). Price-based native trails are not converted: an add's friction cannot move a bid.
- The quantity is reduced until it passes; if none passes, the add is skipped for that minute and re-evaluated later, as an unaffordable add is.
- At the fill, the check is repeated with the actual fill price and the fill bar's open for existing lots. A fill-time failure is a final rejection.
- Comparator: NO_CHECK (the base).

**EN204 — a separate exit for a failed addition (6).**
- Grid: loss ∈ {10%, 25%, 40%} of the tranche's own reserve × consecutive complete minutes ∈ {1, 2}.
- The tranche's fee-inclusive net is its realized net (with buy fees) plus (bid − entry) × open × lot minus the sell fee. A minute without a valid bid resets the count.
- On trigger:
  - only that tranche is sold;
  - pending buys for the campaign cancel;
  - no further add is allowed in the campaign.
- The core keeps its manager. If the core's own exit fires while the tranche sale is pending, the sale widens to every open lot.
- A sale never restores purchase commitment, and the entry clock never resets.
- Comparator: NO_STOP (the base).

**EN205 — whole-lot quantities (6).**
- Grid: initial ∈ {ONE lot, FIT within ₹2,500} × add ∈ {ONE lot, HALF_UP = ⌈original lots/2⌉, FIT within ₹2,500}.
- Comparator: same-initial NO_ADD. Family check: beat the base (FIT/FIT).
- Declared duplicates:
  - FIT/FIT is the base;
  - ONE/HALF_UP has the same path as ONE/ONE, because ⌈1/2⌉ = 1.

**EN206 — contract of the added tranche (6).**
- Grid: add contract ∈ {ORIGINAL, ATM, ATM_BEYOND} × per-add cap ∈ {₹2,500, ₹5,000}.
- Contract definitions:
  - ATM is the strike nearest the decision-minute index close, same expiry and side.
  - ATM_BEYOND is one strike beyond ATM, out of the money.
  - A contract that is missing or without a valid bid means no add.
- Permission, proof and exits are unchanged, and measured on the original core.
- Comparator: NO_ADD. ATM and ATM_BEYOND must also beat the same-cap ORIGINAL cell.
- ORIGINAL/₹2,500 is the base.

**EN207 — later additions to an existing winner (6 + 2).**
- Grid: latest add time ∈ {14:55, 15:00, 15:05} × minimum time before hard flat ∈ {4, 8} minutes.
- The add cutoff becomes min(latest, flat − remaining). It replaces the base's min(entry-window end, 14:55, flat − 4). The base's binding term for NIFTY EARLY entries is their 14:30 entry-window end.
- New campaigns keep their entry window, and hard flat is unchanged.
- **Geometry fact registered now:** every parent's flat is 15:14. A 4- or 8-minute buffer therefore never binds before 15:05, so the 6 proposed cells collapse to 3 distinct cutoffs (895, 900, 905).
- **Pre-registered revision EN207:r1:** latest 15:10 × remaining {4, 8}, giving cutoffs 910 and 906. This makes the remaining axis identifiable.
- Each blocked addition is recorded in diag20 (CUTOFF_BLOCK) with its binding cutoff, and only when gain and proof would otherwise pass.
- Comparator: BASE_CUTOFF (the base).

**EN208 — recovering a missed addition (6).**
- Grid: add chase limit ∈ {4%, 8%} × retry ∈ {NONE, HOLD1, REPRICE1}. 8% is the parent's own chase, so 8%/NONE is the base.
- HOLD1: a rejected add order stays one more observation at its old limit and reservation, with no new submission.
  - It is cancelled if, at that minute's close, permission is lost: state, cutoff, quotes, gain or proof.
  - Exit intents cancel it immediately.
- REPRICE1: after a rejection, one freshly revalidated order at a new limit may be submitted at the same minute's close. It counts toward the six buy submissions per day.
- A second rejection, or a failed revalidation, ends the stage. A cutoff rejection is never retried.
- Comparator: BASE.

**EN209 — aggregate campaign profit floor (6).**
- Grid: arm at campaign net ∈ {1.0, 1.5}R × keep ∈ {25%, 50%, 75%} of its positive peak.
- Campaign net is I.net over every tranche, realized plus fresh-bid liquidation less fees. It is evaluated only when every open contract has a valid bid.
- The floor is keep × peak and only rises. A breach requests liquidation of every lot (AGG_FLOOR20) after the parent's own rules have had their turn. It never guarantees a price.
- The floor also acts on no-add campaigns, so EN209:…:NO_ADD measures the floor on the plain parent.
- Comparator: NO_FLOOR (the base).

**EN210 — do the useful parts cooperate? (16)**
- Grid: controller ∈ {LEGACY, HEADROOM} × cost check × tranche exit × aggregate floor.
- Central settings, fixed now and not chosen from EN201–EN209 results:
  - HEADROOM with A = ₹8,000 and use 50% (D = ₹4,000 at the peak, which leaves room for one add). With A = 4,000, at most ₹2,000 would leave no room to add, so the cost and tranche components could never act.
  - Cost cushion 0.10R, ADVERSE basis.
  - Tranche exit at 25% loss over 2 minutes.
  - Aggregate floor arming at 1.0R and keeping 50%.
- Comparator: EN210:0001, all off, which is the base.
- Family check: every switched-on component must add paired value and wallet against the cell with only it switched off.
- Support counts management states, except the controller-only cell, which counts changed campaigns.

## Screens, nominations and evidence

**Round-18 screens, unchanged:**
- support:
  - management families need at least 10 activated changed states on at least 10 sessions in at least 2 years;
  - allocation families need at least 20 changed funded campaigns in at least 2 years;
- both continuous wallets positive and never halted;
- no unresolved exits;
- independent paired gain over the comparator, and a higher continuous adverse wallet;
- marked drawdown no worse;
- the latest 40 sessions paired ≥ 0;
- entry+1 paired > 0;
- the book, and its paired gain, positive without the best day;
- at least 2 of 3 adjacent one-axis neighbours positive;
- family checks as above.

**Nominations.** At most 2 unique DEVELOPMENT nominees across NIFTY and SENSEX. SENSEX_TRANSPORT is secondary.

**Reporting.** Every cell, control and failure is reported. A cell that cannot change at least 5 NIFTY campaigns (or states, for management families) is labelled ACTIVATION_LIMITED from phase zero, whatever its money.

**Phase zero** (`phase20.py`) runs before any money is read. It keeps only path identity and counts on adverse independent sessions:
- changed campaigns, days and years;
- activated states;
- mechanism counts;
- entry-skip reasons;
- cutoff-blocked adds;
- cross-cell path duplicates;
- EN201 opening-allowance affordability.

Its only permitted consequences are labels: BASE_ALIAS, NOT_IDENTIFIED, ACTIVATION_LIMITED, BELOW_SUPPORT_FLOOR, ACTIVE and PATH_DUPLICATE. No cell is added, removed or retuned because of it.

**Scoring** is once, from the committed freeze, using the same contract as round 18:
- ordinary, adverse and catastrophe independent sessions;
- ordinary and adverse continuous wallets;
- entry+1 and sell+1.

**Registered stress panel** (`stress20.py`): for each family and primary index, the first, middle and last cells and the highest-adverse-wallet cell, with their comparators, plus any nominee. Nine cases each: entry+2, exit+2, ±1 and ±2 ticks, and 1%, 5% and 10% participation.

**Verification** (`verify20.py`):
- every scored file is independently reconstructed: fee events, cash, inventory, marks and wallets with the round-20 allowance;
- fresh-process reruns of the first, middle, last and highest-wallet cell per family and index, plus nominees and their comparators;
- the screens are re-derived.

**Limits** (unchanged from round 18):
- normalized 65/20 lots;
- no dated lot, tick, freeze or fee evidence;
- minute bars only, so there are no queue or subsecond claims;
- one recorded depth expiry;
- the adverse fill model is an assumption, not broker evidence.
