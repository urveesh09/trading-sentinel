# EN171–EN180: ten mechanism families,80 bounded variations

PROPOSED, NOT IMPLEMENTED OR SCORED. The owner requested the next ten families.
Each family is an explicit question with eight nominal variations plus controls.
The Cartesian grids are in family-grid.json. Do not expand them after seeing
money, change the comparator, or treat a nominal cell as independent evidence.
Use PROTOCOL.md for all common execution, support and nomination rules.

The priority is171/172/177 for NIFTY exit management;173/174 for the SENSEX
lead;175/176 for opportunity access and capital;178 for a different reason to
exit losers;179 only on qualified existing quotes;180 is a fixed interaction
test. No family promises no losses or positive returns in every market state.

## Shared notation

At a COMPLETED observation, L is the after-fee net liquidation of the actual
owned parent at executable bid, including all paid buy/partial-sell fees and
the remaining sell fee(s). R is its initial full-premium/fee reserve. M is
maximum observed L since fill. d=+1 call/-1 put. F is synchronized futures price;
X is index price. sigma is median absolute one-minute change of F over the
previous20 completed changes, excluding the current change; unavailable or
nonpositive sigma means the extra condition is unavailable, never filled in.
Use the frozen source's explicit spread proxies in minute research; quotes
use actual depth. Do not call the proxy executable live evidence.

All native hard stop/structural/flat exits retain priority. An exit condition
submits an order for the next eligible fill; it does not guarantee that price.
No short option, margin, borrowed cash, topup, fractional lot or increased daily
loss allowance. New entries remain before15:00 and the existing pre-auction
flat/session contract remains. Features never use an unfinished bar or a later
price from the bar in which an order arrives.

## EN171 — make additional holding time earn its place

**Question:** EN163's gain mostly came from conditional longer holding, not
its special net-floor formula. Can observable continuing progress stop the
fading trades without sacrificing every sustained move?

**8 cells:** progress window{3,5} completed minutes ×renewal block{4,8}minutes
×proof{PRICE,JOINT}. Exact entry/contract/one-lot size is EN163:0008.

Keep EN163 behavior until its1R arm OR a native TIME decision with L>=.25R.
At that profitable TIME decision, grant an initial lease only if the cell's
PRICE/JOINT proof already passes; otherwise bank normally. Its initial floor
is min(.25R,.5*L_at_extension), so a modest winner has some breathing room.
Once L reaches1R, raise that floor to .25R and never lower it. This explicitly
tests the16 positive native time exits, not just the rare doubled trades.
Retain the40-minute total-age cap. Replace automatic permission to remain
open with a lease ending extension_time+renewal_block. At each
completed checkpoint, PRICE renews only if d*(F_now-F_window_ago)>=sigma_now.
JOINT additionally requires L_now>L_window_ago. Renew for one more block only;
missing data/no proof schedules full exit. The40-minute total cap and hard
flat override any lease. If already below the active absolute floor, exit immediately
under that rule; do not wait for checkpoint. No extra lot or add-on purchase.

**Controls:** exact unchanged163; unconditional40-minute hold; long permission
with the same modest-profit extension eligibility/floor but no renewal proof;
bank at the first checkpoint; price-only and cash-only decisions
at identical checkpoints. Report actual renewal requests, renewals, exits,
changed parents, saved losing/giveback money and sacrificed winning money.
Also compare pre-arm/arm/no-arm partitions without changing entries.

**Meaningful rejection:** if all improvement is one old tail, or renewing
cuts the same winners as older activity clocks, retain the finding and reject
the new state rule. Do not extend the lease until a favourite day survives.

## EN172 — tighten protection after price damage, not every premium wiggle

**Question:** unconditional tight trails cut winners. Can protection become
tighter only after an earned gain and confirmed underlying damage?

**8 cells:** fraction of peak net gain retained{.25,.50} ×futures drawback
threshold{1,2}sigma ×consecutive confirmations{1,2}. Same entries and pre-arm
EN163:0008 behavior, plus the additional protection described below. Its
unconditional .25R floor remains binding AFTER the original1R arm; the new
drawback rule can protect a smaller earned gain before that arm.

After M>=.5R, track maximum favourable signed futures level since that trigger. The
additional ratchet is keep_fraction*M, nondecreasing. It triggers only when
L<=ratchet AND the signed future has fallen from that peak by threshold*sigma
for the required number of completed observations. Recovery or missing futures
resets confirmation. Keep the hard40-minute cap. A one-bar premium dip without
underlying damage cannot trigger this ADDITIONAL ratchet. Missing futures never
disables the base absolute floor/hard stop or suppresses a pending exit.

**Controls:** unchanged163; unconditional same net ratchet; structure-only
exit after .5R; both fixed keep fractions at common clocks. Mark how many trades
ever reach .5R BEFORE scoring net. Capture sellable drawdown after trigger and
actual fill loss; never report a ratchet as guaranteed locked cash.

**Rejection:** no activated states or a sole known big winner is INCONCLUSIVE;
greater aggregate giveback/negative tail-adjusted improvement is not rescued
by a prettier peak-to-exit chart. This differs from a faster initial stop.

## EN173 — separate a strike touch from an accepted crossing

**Question:** SENSEX166 improved with premium confirmation. Was that proof of
continuation or merely the clock/strike being selected differently?

**8 cells:** event deadline{3,5} completed bars ×acceptance{CLOSE_HOLD,
RETEST_HOLD} ×premium proof{MONOTONE_2,NET_FRICTION_2}. Primary SENSEX; NIFTY
is an explicitly separate transfer check. Start from166's frozen13:00 ATM±2
directional contract set and raw zero-band simultaneous index/future crossing.
Create a candidate event without requiring premium confirmation at inception;
freeze its d,strike,j,basis and event ID. No retrospective strike substitution.

CLOSE_HOLD requires two consecutive POST-cross closes on the correct side of
the strike in both X and basis-adjusted F. RETEST_HOLD requires, in order:
one later close beyond .5sigma, a subsequent close returning to the±.5sigma
strike band, then a later close beyond .5sigma on the correct side; never infer
this sequence from one OHLC bar. The basis uses the previous10 completed
F-X observations at event creation and stays fixed for this event. At the first
valid acceptance before its deadline, MONOTONE_2 requires two consecutive
strict increases in the SAME option's bid; NET_FRICTION_2 requires its net
two-bar bid increase*lot to exceed the then-estimated one-lot roundtrip spread
and fees. Submit at that close; fill later, with1250 parent reserve/one lot.
If several candidates qualify together, use166's deterministic distance/strike
tie-break. Invalid index/future crossing cancels the event; no unlimited retry.

**Controls:** unchanged166; raw crossing with exactly the same decision delay;
acceptance without premium proof; premium proof without acceptance; matched
random-side opportunity controls. Log inception→confirmation→intent→fill
separately. This isolates information from the cost of waiting.

**Rejection:** better direction but negative after-fee return is a failure;
six lucky trades are not a reliable replacement. No lowering confirmation
after seeing a missed winner. Slot173 is not already a profitable strategy.

## EN174 — buy useful exposure, not just the cheapest affordable premium

**Question:** SENSEX and NIFTY buy very different contracts at the same cash
cap. Can strike choice improve payoff economics at IDENTICAL166 events?

**8 cells:** hypothetical underlying move{2,4}sigma ×ranking objective
{ABS_NET,NET_PER_RESERVE} ×OTM search depth{1,2}steps. Freeze166:0004 entry
event times/directions and exit rule; change contract selection only. Include
ATM through the chosen directional OTM depth in its13:00 frozen set. One lot,
1250 full-premium/fee cap, no extra leverage. If none affordable, skip honestly.

For each candidate contract with both adjacent same-expiry strikes observed
at the same completed timestamp, estimate its cross-sectional payoff slope:
calls (C[K-step]-C[K+step])/(2step); puts (P[K+step]-P[K-step])/(2step).
Reject missing, nonmonotone or out-of-[0,1] slopes; do not clamp bad chains into
valid signals. This is a slope PROXY, not a measured Greek or a return forecast.
Score = slope*(shock*sigma)*lot - estimated one-lot roundtrip friction.
Rank by score, or score/reserve. A negative best score is recorded and still
eligible: this is a contract ranking experiment, not another untestable entry
gate. Ties: lower reserve,then lower strike. Order limit/reserve use real prices,
not this scenario score. No extrapolated chain price can become a historical fill.

**Controls:** original strike; nearest affordable; cheapest affordable;
random affordable strike with the same times/one-lot room. Report absolute net,
net per rupee, delta-proxy, premium, spread, costs, tail retention and rejected
coverage. Dated lot replay is separate from normalized parity (PROTOCOL.md).

**Rejection:** if the formula only reproduces nearest-affordable choices,
label aliases and prefer the simple rule. No claim of predictive edge from
the option merely being mathematically convex.

## EN175 — recover a missed entry only while its reason remains valid

**Question:** one-shot signal consumption can lose an opportunity; chasing an
old signal can buy its reversal. Can one bounded fresh intent recover useful
entries without pretending stale prices are fills?

**8 cells:** retry deadline{1,2} completed bars after the first rejected fill
×maximum extra purchase cost{.05,.10}R_signal ×proof{STRUCTURE,JOINT}.
Primary parents:163:0008 NIFTY and166:0004 SENSEX, separately. R_signal is the
initial one-lot limit-price reserve. Only a rejected/unfilled ORIGINAL buy can
create a retry candidate. Never after any successful fill or partial inventory.

At the next eligible COMPLETED observation before the deadline, STRUCTURE
requires the original directional index/futures conditions remain valid and
neither has reversed against its inception close by more than sigma. JOINT
additionally requires the same option's bid>=its inception bid. Recompute the
marketable limit, costs, visible/bar capacity and remaining risk. Reject if
incremental purchase cost exceeds the cell's R fraction, the original entry
window ended, any book halt is on, or the one lot no longer fits. Freeze the
same contract; one retry max, at most TWO total buy submissions for the day.
The retry consumes the second submission even if rejected. No cancellation or
retry replenishes that budget. A fresh retry fills no earlier than the next
eligible observation after it is submitted. Never inspect an arrival bar's
future CLOSE before filling at its OPEN.

**Controls:** no retry; same bounded retry without revalidation; same
revalidation with retry disabled; matched one-bar delayed entry. Keep all missed
opportunities in the denominator. Synthetic proof of mechanical recovery does
not establish positive expectancy. Whole-lot/fee feasibility preflight first.

**Rejection:** if no first fills reject in the frozen data, this family is
inert/inconclusive, not a successful reliability upgrade. Quote data can later
test the same protocol; a passive order never gets assumed queue priority.

## EN176 — shared capital with an honest early-only benchmark

**Question:** the strongest allocation result came from removing reservations,
but most extra continuous profit was a funding-path effect. Can a simpler
shared book improve economics rather than only dodge earlier drawdown cuts?

**8 cells:** early banker{S,T} ×early size{ONE,NATIVE} ×late permission
{ALWAYS,DAY_NONNEGATIVE}. NIFTY only; unavailable SENSEX OI is not synthesized.
Early13:00–14:30 uses the actual frozen S/T entry/exit/selector. NATIVE keeps
its exact normalized lot sizing, ONE caps it at one lot. Late14:30–15:00 uses
native N one lot with the existing two-bar option/future payoff agreement.
No reserved cash or submission. One open parent, at most2 buy submissions,
original2500 total loss reserve and original non-resetting wallet brakes.
DAY_NONNEGATIVE permits late risk only when net ACTUALLY REALIZED that day
is>=0; zero with no earlier trade qualifies. MFE/unrealized profit does not.

**Controls:** each exact early banker/size alone; late alone; unchanged14
SHARED; reserved162; same total submission cap. Report independent paired net
and full continuous-wallet net separately. Attribute every changed late access
to risk reserve, submissions, open parent or actual P&L condition; report lost
early retries/winners. No weekly reset or borrowing swept profit.

**Rejection:** beating normalized losing N is irrelevant here. It must beat
its own early-only control economically to qualify as a combination. A better
continuous wallet with flat/worse independent net is CAPITAL_PATH_ONLY and
must not be called a stronger signal. A smaller DD with less profit is a
documented risk/return tradeoff, not dominance.

## EN177 — change the held trade's action with the observed market state

**Question:** use state to choose an exit action, rather than adding another
entry veto or fitting an unsupported learned model.

**8 cells:** efficiency window{5,10} ×threshold{.35,.55} ×mode{LATCHED,
REVERSIBLE}. Same one-lot native N entries/fees as163. At the first native
time/2x decision OR first L>=1R, whichever occurs first, calculate
ER=abs(F_now-F_window_ago)/sum(abs(one-minute F changes)). Zero denominator
or missing data means unavailable/cash action, not a profitable trend label.
CONTINUE only if L>=.25R, ER>=threshold and signed futures displacement>0.
Otherwise bank at that decision. Continuing starts with a positive net floor
min(.25R,.5*L_at_continuation), raised to .25R once L>=1R; it never decreases.
Native hard safety and40-minute cap remain. LATCHED retains the first decision. REVERSIBLE exits
when ER<threshold-.15 OR signed displacement<=0 for TWO consecutive complete
observations after continuing; missing data resets that count and leaves base
protection working. Never flip or add a new position on the state change.

**Controls:** unchanged163; always-bank; always-continue with same safety;
direction-only at identical clocks; prior-registered session-level permuted
state null. Record decision support, state switches, continuation payoff versus
selling then, and cash returned earlier. This is a small deterministic state
machine, not evidence that an AI understands the day's eventual regime.

**Rejection:** if ER is a duplicate of the original entry trend criterion or
the state never changes a funded action, collapse it. Do not weaken the old
100-state learned-model floor: this is a different, explicitly nonlearned test.

## EN178 — distinguish an option that fails to pay from a wrong direction

**Question:** some correct index moves still lose on options. Can an early
exit identify failure to convert favourable movement, rather than using a
faster version of the same whipsaw-prone premium stop?

**8 cells:** probation{3,5}minutes from fill ×required favourable futures move
{1,2}sigma ×net liquidation debt{.10,.25}R. Apply to the fixed163 NIFTY and166
SENSEX parents separately. Check ONCE at the first completed observation at
or after probation age; do not slide this to the best retrospective minute.
Exit only when d*(F_now-F_at_fill)>=required*sigma AND L_now<=-debt*R.
Exclude an already armed profitable-tail state. Native stop/structure always
acts first; a missing quote cannot become a successful exit. Missing probation
evidence means no extra decision, explicitly counted. No direction flip/re-entry
exception. Fees are included, so this tests an economically meaningful debt.

**Controls:** identical parent without probation; time-only exit at that age;
loss-only and move-only exits; unchanged native premium stop. Decompose gross
option movement, spread and paid/estimated fees; do not label every residual
as theta or IV without identifying data. Count saved bad trades AND cut
recoveries, not just the number of losses stopped earlier.

**Rejection:** if hard stops already cover these states, mark inert. If gains
come from routinely paying another roundtrip/re-entry, net accounting rejects
the improvement. Do not change entries or increase the ticket to hide fees.

## EN179 — make a profitable exit's execution uncertainty measurable

**Question:** can bounded marketable price limits reduce bad profit fills
without turning the backtest's desired exit into fictitious locked profit?

**8 cells:** sell-limit giveup{1,2}ticks below decision best bid ×deadline
{1,3}seconds ×scope{TARGET_ONLY,ANY_POSITIVE_DISCRETIONARY}. Quote track only,
on already-available qualified evidence. TARGET_ONLY means profit target;
the second scope also includes positive discretionary time/lease exits.
Hard/structural/net-floor/emergency/flat exits NEVER wait under this family.

At a relevant exit, fix a minimum sell limit at decision_bid-giveup*tick.
After measured/specified arrival latency, walk only fresh actual displayed bids
at or above that limit, using whole lots and shared consumed depth. If unfilled,
retry on subsequent fresh updates until deadline, then remove this price
restriction and walk fresh available bids. Absence of bids remains pending or
unresolved; no98%-of-LTP fill or automatic settlement fill. Sell only inventory
held; charge each actual sell order and reserve its possible fee. This is a
MARKETABLE-limit protocol, not a resting-order queue simulation. A quote
refresh alone does not prove replenishment of previously consumed liquidity.

**Controls:** immediate depth walk; same arrival latency with no limit;
no queue-fill credit; unrestricted price walk. Stress arrival .25/1/3seconds,
timestamp offsets and missing depth without selecting the fastest case.
Require reception/exchange times and source sequencing; quotes arriving after
an order cannot be moved before it. Minute data cannot test this slot. No new
Production export or download is part of this specification.

**Rejection/lesson:** fewer than20 eligible funded exits on10 distinct expiries
means execution findings are descriptive/inconclusive. If unavailable, report
exact fields/dates needed, not a fabricated strategy profit. Quote replay still
cannot establish our true live queue fills or market impact.

## EN180 — combine fixed central mechanisms, with every ablation

**Question:** can the good pieces cooperate in the strongest relevant parent
book, instead of nominating a combination that only beats a weak reference?

**8 masks:** retry{off,on} ×renewal{off,on} ×contract_or_allocation{off,on}.
Evaluate each index separately; there are8 policies with explicit per-index
bindings, not a universal strategy that silently substitutes missing features.

- NIFTY000 is exact14 EN162:0006:SHARED, not losing normalized N. Retry uses
 175(deadline1,extra .05R,JOINT) on its eligible entries. Renewal uses
 171(window3,block8,JOINT) ONLY on late native N; S keeps its banker exits.
 Third bit caps early S at ONE lot; late permission remains unchanged.
- SENSEX000 is exact166:0004. Retry uses the same central175 protocol.
 Renewal uses171(window3,block8,JOINT), including the profitable native TIME
 extension rule. The ordinary unarmed166 cap is24 minutes, rather than8;
 its unchanged TIME decision is the checkpoint for the modest-profit extension.
 Once an extension/arm qualifies, the40-minute total renewed cap applies.
 Third bit uses174(shock4,NET_PER_RESERVE,maxOTM2). No OI substitute.

These central choices are fixed now, not winners selected from171–179 results.
All8 masks must be reported;111 must beat000,100,010,001 AND all three
leave-one-out masks on paired independent economics to claim complementary
components. Keep the same risk, slots, arrival and entry episodes across masks;
where a component legitimately changes later access, explain that path.
No component must beat itself; no choosing a different centre after scoring.

**Controls/rejection:** exact000 parity is mandatory before candidate score;
if a bit is inert or two masks have identical financial trades, label aliases.
Compare literal S/T/E03.2/EN55 externally with their sizes clearly disclosed.
A strong isolated case study does not automatically make111 reliable. The
round can finish with zero nominations; it cannot manufacture a new winner.
