# Round15 exact implementation contract — pre-score

Pinned proposalb5ea11a9:80 cells171–180, finite controls and original14 parents.
Every existing date is development. Extra181–185 are not part of this freeze;
if motivated later, a separate registration will disclose that dependency.
No runtime/Production/normal F&O/configuration/migration, broker/Telegram,
acquisition, capital, registrations, push or deployment changes.

## Clocks, lots and unchanged financial safety

The inherited tape's minute[i] is its bar COMPLETION. OPEN at i has time
minute[i]-1. Strict elapsed age=minute[current]-[minute[entry]-1]. Original
row-count age is retained only for explicit LEGACY parity. Fills follow the
decision bar at subsequent OPEN proxies, so contiguous zero-latency boundary
fills are still idealized minute execution. Never claim seconds precision.
Missing rows consume wall time. Native safety/target logic is reused directly;
the native time predicate receives correct elapsed age without changing real
entry indices or feature indices. Ordinary cooldown is five wall minutes from
the actual close fill. A delayed new buy arriving at/after its entry cutoff
is refused. These changes apply equally to each strict candidate/control.

The normalized lots65/20 and frozen NFO/BFO charges remain for comparability.
Dated-contract track is unavailable without validated exact contracts/lots,
ticks and historical costs; no circular dates backfilled as an exact master.
Principal, whole lots, full-premium+order-fee reservation,2500 max daily loss,
30000 own wallet, original drawdown steps/hard4000 halt and50% profit sweep
stay unchanged. One parent,≤3 open lots,≤2 submitted buys/day, including failed
buys/retries. No new funded exposure after a halt; exits keep operating.

20% eventual bar volume and OPEN spread/slippage remain research proxies, not
visible depth or a queue fill. Hard/structural/flat safety has priority. Pending
exits retry and survive state serialization. Missing bids remain no-fills;
unresolved positions get a separate full-premium writeoff, never a fake sale.
Costly partial exits remain capped by one sell order per original lot.

## Policy bindings and clarified controls

TAIL=14 EN163:0008 (one lot,1R arm,.25R floor,40 cap). CROSS=14 EN166:0004
(zero approach band,two increasing bids,24 cap,one lot1250 reserve). SHARED=
14 EN162:0006:SHARED. N/N_ONE/S/T/B1 are exact normalized14 reference rules.
AUTO=TAIL NIFTY,CROSS SENSEX. COMBINED=SHARED NIFTY,CROSS SENSEX.
All full base/early S/T fields are frozen along with settings/source hashes.

-171: start lease at1R or native positive TIME with≥.25R and proof. Floor
 min(.25R,.5*current net),raised to.25R at1R; cap40 total actual minutes.
 Native stops already ratcheted before extension never loosen. Renewal proof
 uses exact prior wall-minute observation; missing ownership/net history is
 not progress. UNCONDITIONAL replicates14 LONG semantics with strict age;
 ELIGIBLE_LONG keeps identical initial lease eligibility,never denies renewal.
 BANK_CHECKPOINT,PRICE_ONLY,CASH_ONLY differ only at their stated checkpoints.
-172: same TAIL plus protection after peak≥.5R. Signed favourable futures peak
 begins at that trigger. Need both net-giveback and consecutive underlying
 drawback; missing/nonconsecutive readings reset. Unconditional and structure-
 only controls strip one predicate. Base absolute floor remains independent.
-173: raw zero-band crossing starts a fixed event/contract/basis; one event per
 frozen strike. Invalid crossing means X or adjusted F<-0.5sigma on the
 directional side; missing data cancels the current event. Post-cross hold
 needs two consecutive good closes; retest is three different observations.
 Deadline is3/5 elapsed minutes, so missing bars do not extend it. Multiple
 accepted events use closest distance/lower strike; nonchosen events expire.
 DELAY_ONLY waits fixed2 bars (hold) or3 (retest),with no acceptance/premium;
 this is a delay diagnostic, not perfectly matched event support. TIME_MATCHED
 preserves the candidate's actual confirmed episodes and is an explicit
 financial alias, not an additional corroboration. Other controls remove only
 acceptance or premium. Five retrospective side nulls permute entire side
 vectors between sessions with equal event count; counterpart strike must
 exist/fit. These nulls are not causal trading policies.
-174: exact14 CROSS event stream,original strike unchanged for ORIGINAL control.
 Rank only quoted affordable members of the frozen ATM+OTM set, with valid
 same-side neighbours/slope. All rank controls share that slope-coverage mask,
 while ORIGINAL retains native coverage; report that difference/matched subset.
 NEGATIVE best scenario scores remain eligible,never theoretical fill prices.
 Five fixed-seed random-strike controls preserve candidate event clocks.
-175: only a genuinely rejected first buy creates one pending retry; no credit
 restored to the two-submission budget. At subsequent completed observations
 inside1/2-minute deadline, original directional levels must not reverse more
 than sigma; this means inception-level structural validity,not requiring a
 fresh duplicate E03 pulse. JOINT also needs bid≥inception bid. Extra all-in
 purchase fee/principal cap derives from the original one-lot limit reserve.
 Recomputed order must fit room/cash/cutoff and fills only on a later row.
 NO_RETRY matches AUTO; NO_PROOF strips price-progress conditions,not capacity,
 data,deadline or risk caps. No partial buy can request a second buy.
-176: actual early S or T signal independent of the other; early one-lot cap
 optional. Late N keeps its native selector,one lot and two-bar option/future
 agreement. DAY_NONNEGATIVE reads only closed realized net,zero qualifies.
 Own comparator is its exact EARLY_ONLY control,not losing N. No reservations.
-177: first native time/2x or1R checkpoint chooses BANK/CONTINUE; modest≥.25R
 winners can continue. Price efficiency window/threshold/phase transitions
 match proposal; missing efficiency never means a reversal reading. PERMUTED
 controls move whole-session ER/displacement panels between sessions at the
 same wall time, five fixed seeds. Retrospective null only,not a forecast.
-178: one probation at first complete observation≥3/5 elapsed minutes; the
 inherited hard exit still wins. Missing probation data is counted but no
 invented decision; already armed tails are exempt. TIME/LOSS/MOVE controls
 remove one or both substantive predicates at the exact same checkpoint.
-179: separate marketable-limit SELL kernel with clock/whole-lot/VWAP checks,
 shared persistent per-instrument/price consumption and owned inventory.
 Refresh alone does not replenish. No resting queue fill credit. Actual hard/
 floor/flat exits bypass delay. Existing exported quote coverage is inspected
 read-only; insufficient matching expiry parent evidence means no financial
 strategy score. Minute runner explicitly refuses this family.
-180: all8 masks retain the fixed central settings from proposal. NIFTY early
 S remains banker; renewal acts only late. SENSEX ordinary unarmed24-minute
 clock stays until extension qualifies.000 exactly matches COMBINED. Third
 bit is early one-lot NIFTY versus contract ranking SENSEX, explicitly distinct.

Pure local caching is by full declared settings and owning retained tape.
Canonical aliases remove only demonstrably unused fields (e.g174 ORIGINAL,
175 NO_RETRY,176 LATE_ONLY). Alias receipts keep all nominal labels. No global
id-only cache, feature mutation or candidate-result-driven parameter changes.

## Frozen evaluation and receipts

Use proposal PROTOCOL.md's stronger development gates, not14's weaker N screen.
Exit171/172/177/178 support≥10 economically changed activated states over≥10
distinct sessions and≥2 changed-state years; others≥20 changed funded parents
over≥2 changed years. Consideration alone (PROBATION_CHECK) is not activation.
Every candidate/cohort gets a status; transport is never primary. Main index
scope:171/172/176/177 NIFTY,173/174 SENSEX,175/178/180 both. All transfers
remain separately visible.179 has no candidate profit without qualified quotes.

Financial gates: positive ordinary/adverse continuous net,no halt; positive
independent paired gain and adverse continuous gain against OWN comparator;
no greater adverse marked DD; recent40 paired≥0; entry+1 paired>0; positive
independent net without best day and paired gain without best improvement day.
At least2 of the3 immediate grid neighbours must have positive own paired gain.
180111 must beat all7 other masks;000 is its matched parent. Inconclusive,
capital-path-only,tail-research-only and risk-tradeoff labels do not qualify.
At most2 unique PRIMARY economic nominations, ranked by paired improvement
without best,then lower DD,then ascending key. No live/fresh qualification.

Reports separate ordinary/adverse/catastrophe, independent days and continuous
wallets, modeled fills versus assumed/unresolved values,actual3/5/10x cashouts,
year/recent/tail dependence,controls/aliases,clock-only reference changes and
source limitations. Independent verifier rebuilds cash/fees/inventory,clocks,
wallets and marked DD and reruns all reported leads and per-family samples.
All80 cells,source errors/checkpoints and exact commands/exits are retained.
