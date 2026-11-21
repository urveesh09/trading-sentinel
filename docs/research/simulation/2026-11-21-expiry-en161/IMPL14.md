# EN161–EN170 implementation contract — before score

The owner authorizes all ten families/80 cells. Proposal/grid remain immutable
in2026-11-21-expiry-failure-audit-en161. New source lives here. All history is
already exposed development evidence. No acquisition, Production/runtime,
normal F&O, registrations, deployment, margin or capital increase.

## Explicit implementation details and bounded controls

N is literal native E03.2 rule/evaluator, normalized to put/call multipliers1,
3 lots,2 submissions/parents,2500 day budget/loss room. Use the versioned
queued whole-lot safety executor for N and every new candidate. S/T/B1 literal
controls reproduce round13. Native E03.2/EN55 external references use their
original executor/budget: labelled external, not falsely matched sizes.
All native N fields are bound in freeze via families14.native source, effective
rule bindings and tests. No scout/passive/adds in new candidates.

Engine14 is a versioned engine13 copy with only callbacks for room, sell/close
receipts and entry metadata. Old source untouched. Minute fills use eventual
bar volume20% and next OPEN spread proxies, not live depth/queue promises.
flat914 means decide at15:14; the subsequent row's OPEN is the15:14 opening
boundary. Pending exits retry if no fill, with no artificial successful close.
No fill beyond the stored contract-session end; unresolved inventory is valued
at zero in the loss model, separately labelled. Three scenarios and ordinary/
adverse wallets stay separate. Native partial-target retries can differ from
the safety executor; literal originals are separate controls.

The audited prefix14 signal cache scope is used to rebuild normalized N arrays.
All retained tapes have causal features and separate local caches. No signal
function keys ephemeral tapes by unowned global identity in this version.

-EN161 keeps N's8-minute unbanked clock.40/60 is total age of the remainder,
 not an automatic extension of all trades. Choose minimum integer bank qty;
 only actual net sale receipts satisfy recovery. A gap that under-recovers
 schedules remaining sale, never labels a fictitious funded runner. BANK uses
 full sale at same trigger; LONG delays target/time to40/60 with native safety;
 ORIGINAL uses old partial-runner ladder at the same target. Partial controls
 and recovery aliases are retained. Native hard/trail/structure/flat take
 priority. This differs from a claim that the original runner had an8-minute
 terminal lifetime; it could already run to flat.
-EN162 early S uses its actual banker rule/selector. Allocation scales with
 the existing drawdown allowance. One early submission is reserved except
 SHARED. Late one lot uses N; unused early budget cannot enlarge late sleeve.
 Controls SHARED,LATE_ONLY,EARLY_ONLY,EQUAL. Global halt remains binding.
-EN163 before arming preserves native8-minute clock/target. After arming,
 target/time replaced by absolute net floor and24/40 cap; inherited stops
 never loosen. LONG ignores floor, BANK native one-lot, PREMIUM converts floor
 to an entry-price ratio, PEAK retains85% of observed net peak. All mark-to-fill
 gaps remain losses when they occur.
-EN164 signed prior20-change response plus absolute residual quantile. Risk
 estimate=max(native35% mid premium,abs(delta)*native ATR invalidation+residual).
 Use conservative intent-limit fees for lot sizing, never exceed full-premium
 reserve. Missing fit may permit1 lot ONLY if planned native35% risk and full
 reserve fit. Controls native,one,integer half/quarter lots,stop-only risk.
-EN165 odd pairs3/5 are symmetric around the12:45 ATM. Normalize CE-minus-PE
 changes by window-start pair premium; friction is both legs' one-lot spread
 plus buy/sell fees per share. Require futures same-window agreement. Missing
 resets rearming. FUTURE-side control is necessarily direction-alias on these
 clocks and is labelled as such, not independent corroboration. Add RANDOM_TIME
 control to test timing: preserve each day's candidate side count/eligibility,
 choose times without P&L. RANDOM permutes labels over the cohort preserving
 total side count, explicitly a retrospective null, not a causal deployable
 strategy. Both use fixed seed20261121. UNADJUSTED uses raw leg-positive votes;
 NATIVE_EXITS applies N8/split exits to identical breadth entries.
-EN166 freeze ATM+2 OTM per side at13:00. Crossing of approach band must occur
 simultaneously in index and basis-adjusted future; premium confirmation uses
 previous1/2 bars. Ties choose closest distance,lower strike. Exact fixed strike,
 1 lot≤1250. Controls no-premium,native side at crossing,random equally affordable
 same-side frozen strike. Report inert/unaffordable events.
-EN167 compares20/35/50% stop×2/3x×12/40 hold at planned450 sizing. Equal-one-lot
 and unscaled-native-size controls isolate exit versus quantity effects. Own
 comparator N_RISK450 uses the native35%/2x/8-minute ladder at planned450.
-EN168 training panel consists of actual funded N-one-lot states reaching the
 first minute8/2x decision. Labels replay the identical owned parent with BANK
 versus24/40/60 CONTINUE, preserving hard/trail/structure exits, subsequent
 fills and entry costs. No subsequent parent is mixed into the label. Earlier
 COMPLETE expiry samples only; min100 states/30 distinct days. A200-resample
 expiry-group ridge10/100 bootstrap takes the10th percentile of predicted
 incremental value; only positive continues. This is a research confidence
 proxy, not a guaranteed calibrated return interval. Sparse support must remain
 UNTRAINABLE/BANK. Controls BANK,CONTINUE,prior-only permuted labels. The older
 one-minute model is an external documented comparator, not falsely normalized
 and re-labelled as this policy. No lowering support threshold to force activity.
-EN169 one-lot2x bank, examine replacement only after confirmed close; same
 direction cash/future2-bar agreement. Next submission bypasses ordinary5-bar
 core cooldown. Cost/quantity/unused buy limit still binding. Original strike
 plus1/2 OTM steps, reserve≤250/500,50% actual realized net,remaining day risk.
 Replacement3x/35%/24–40 cap,no retry. BANK forbids a new core after first parent;
 KEEP holds original under same longer cap; SAME_STRIKE isolates contract swap.
 Earlier EN65/133 are exposed external studies, not claimed same-sized parity.
-EN1708 fixed masks match N's size/13:00–14:30 window. Entry component changes
 signal only (not EN165's standalone one-lot allocation); risk and tail keep
 literal central parameters.000=N_EARLY.111 must beat000,001,010,100 paired net.
 Singles are not required to beat themselves. Masks/source fields not selected
 using scored results. All controls and aliases remain visible.

## Frozen development screen

For EXIT families161/163/168/169 require≥10 changed funded management states;
other families≥20 changed funded parents. Economic identity excludes reason
strings/wrapper IDs, counts contract/direction/fill-time/quantity/price/fee/net.
Require positive ordinary/adverse continuous P and no halt. ENTRY/EXIT also
requires positive adverse own-base paired net and wallet improvement, no higher
adverse marked drawdown, recent40 paired≥0 and entry+1-bar paired>0. Year and
best1/2 removal are mandatory descriptions, not impossible universal gates.

RISK164 requires both ordinary/adverse retain≥90% of POSITIVE base continuous
P and strictly lower marked drawdown; no entry-alpha requirement.167 has BOTH
independent ENTRY/EXIT and RISK screens; passing only RISK is labelled that way.
168 must actually meet training support, not merely match BANK. COMBINATION111
must beat all fixed components as above. All failures/inconclusive states are
retained. Rank qualifying cells by paired improvement, or drawdown reduction
for RISK-only, then descending policy ID tie; deduplicate economic ledgers,
at most2 DEVELOPMENT nominations. No historical qualification/live promotion.

## Before/after scoring

Mechanics/tests and baseline parity precede freeze; only synthetic candidate
outcomes are inspected during development. Preflight records real signal and
affordability counts, not candidate P&L. Source/data/registry/preflight hashes
are committed before score. Checkpoint states/started marker are never deleted
to retry another parameter set. Scoring fixes model panels under same source.
Independent cash/fee/quantity/reserve/sweep/halt checks and fresh first/middle/
last samples per family plus external references follow. Report full ledgers,
tail cashouts, components, calendars, training support, limitations and failures.
