# Fifteen families, EN344–EN358

Read CONTRACT34 first. These are hypotheses,not expected gains. There are68
primary parameter cells. Every cell receives the required available contexts,
indices,fill models,controllers and stress arms;unsupported books remain explicit.
Controls do not count as independent discoveries. No post-score winner feeds a
later family. Exact grids and fixed component IDs are in grids34.json.

## EN344 — Enter when the option's projected move first pays its costs

**6 cells:** forecast horizon {1,2,4} minutes × futures agreement {OFF,ON}.

New source,not an exit/filter on B's existing entries. On each completed minute,
d=sign(X_t−X_(t−3));zero/unknown direction cannot trade. Pick the actual option
for d and compute P(H),C1. Emit when P(H)L crosses up through1.5C1. Require an
observed valid below-threshold predecessor;run warmup continuously. The episode
rearms only after two consecutive valid readings below1.0C1,or a valid direction
change followed by a new upward crossing. UNKNOWN cannot rearm. Agreement ON
requires d*(F_t−F_(t−3))>0. OFF still needs all price inputs used by its own gate;
missing futures cannot be represented as artificial agreement.

No ER/ADX or break-of-range requirement:the question is whether an economically
promising move can be entered before the strict trend detector recognizes it.
Hold/size/limit use the common source book. Horizon2/ON is the fixed EC2 component
(EN344:0004),selected now by definition,not after results.

**Controls:** EC2,raw same-clock direction events without economic hurdle,archived
C10/L/B,hashed random side at identical candidate times,one-lot view. Compare ON
and OFF both on their full supported populations and on common fresh-input times.
**Learn:** whether this creates new profitable dates rather than expensive extra
activity,and whether a longer projection merely inflates optimism. Minute panel
and separately lifted native execution supported;no synthetic subminute sources.

## EN345 — A fixed economic price ceiling with a short validity period

**4 cells:** retain {25%,50%} of forecast net edge × order validity {5,15} seconds.

Source EC2;native execution only. At original decision freeze chosen j,A0,B0,P2,
fees and end forecast price T=max(0,B0+P2). With positive expected one-lot net
e0=(T−A0)L−buy_fee(A0,L)−sell_fee(T,L),solve the largest legal price tick Amax
satisfying (T−Amax)L−buy_fee(Amax,L)−sell_fee(T,L) >= retain*e0.
Also cap Amax at1.02*A0. Submit one marketable capped attempt after the declared
arrival;cancel if validity elapsed. Reserve at Amax,never actual fill hope.
Neither T nor the ceiling rebases after price runs away;no resting-touch fill or
retry is assumed. Zero/negative e0 means refusal. Preserve the native hard exit.

**Controls:** original1% cap at the same validity/arrival;original EC2 order
contract;fixed source/contract/limit/exit-clock endpoint diagnostic separate from
stateful strategy replay. Stress1/3/10/60sec arrival and execution polling.
**Learn:** whether limited extra price headroom buys genuine remaining payoff or
just expensive chases. Five/fifteen-second validity cannot be tested on minute
bars;mark older years UNAVAILABLE,not as losing or zero-fill books.

## EN346 — Economically ready before a breakout versus waiting for the break

**4 cells:** setup ER10 {0.45,0.60} × placement {EARLY_INSIDE,CONFIRMED_OUTSIDE}.

At an EC2 cue,require same d for3- and10-minute index movement and the selected
ER10 threshold. Freeze the preceding five-minute X range,excluding the cue bar.
The cue must lie in the directional outer quarter **inside** this range. EARLY
emits immediately. CONFIRMED waits at mosttwo completed minutes for the first
close beyond the frozen boundary in d. Recheck current P2 and inputs at that
actual decision,choose j causally there,and anchor its own original1% limit.
One signal per setup,independent of whether an order fills. Opposite direction,
missing required evidence or expiry of the two-minute setup cancels it.

**Controls:** EC2,same setup cues with immediate fixed placement,original parent
range/breakout references and equal-time random side. Keep cue-to-entry delay,
missed winners and additional early losers. This is an explicit early-vs-confirmed
contrast,not another claim that second-push confirmation always helps.
**Learn:** whether waiting burns the economic opportunity or avoids false starts.
Full available minute panel;native execution uses these exact minute cue clocks.

## EN347 — A genuinely renewed setup after a controlled pause

**4 cells:** maximum pause {3,5} minutes × maximum retracement {40%,60%}.

Track every EC2 cue and its directional X peak,whether or not it filled. After a
positive excursion,wait for P2 to fall below one-lot cost and X to retrace at
least20% of that cue-to-peak move. Freeze peak at the first qualifying retracement.
Require one completed minute inside[20%,maximum] retracement. Then emit one new
cue only if P2 crosses back above1.5C1 and both X and F move in d over the latest
minute,before the pause expires. Zero excursion,excess retracement,opposite cue
or missing evidence invalidates the episode. No stale cue is queued for a free slot.

This standalone book trades the renewed cues only;EC2 is a separate control.
Each new decision chooses its own contract/limit because it is a new observed
setup,not a rebased retry or averaging into a losing position.

**Controls:** EC2,old EN14/EN30 second-push source where compatible,renewed cues
without P2 at identical episodes,hashed side. **Learn:** whether cost reset and
recovery change the negative prior second-wave result,or merely repeat it.
Full minute panel plus separately lifted native execution.

## EN348 — Repair after a large move, instead of blindly fading an impulse

**4 cells:** shock retracement {50%,75%} × accepted repair {1,2} minutes.

A source episode starts with abs(r_t)/Sigma20 >=2.5,using scale ending before
the shock. Freeze pre-shock X,shock close and direction. Over the nextsix minutes,
look for an opposite move retracing the specified fraction of the shock. It must
remain beyond that repair threshold for the tested number of consecutive valid
completed minutes;missing evidence resets acceptance. Require current1-minute
X/F movement in the repair direction and P2 paying costs for that direction.
Emit once;do not require the earlier shock option to have filled. A renewed
shock beyond the old extreme cancels this repair. No overlapping shock episode;
six-minute rearm delay after its end.

**Controls:** shock continuation at comparable accepted times,repair without
economics,random side,and prior broad impulse-fade/failed-excursion references.
**Learn:** whether confirmed structural repair differs from the repeatedly losing
"fade every spike" idea. Large observed returns are not proof of news or a formal
jump. Minute panel/native execution;no intrabar high-low sequence is inferred.

## EN349 — Local volatility expansion with distributed directional movement

**4 cells:** v3/v15 crossing {1.5,2.0} × maximum concentration {0.70,0.90}.

Generate a cue on the first valid upward crossing of the variance ratio. Require
ER3>=0.60,d=sign(last3 X move),same-direction3-minute F move,and no single return
exceeding the tested share of the three-return squared movement. Evaluate P2
for the selected option at this cue. Rearm only after two valid completed minute
ratios below1.0;UNKNOWN does not reset. No whole-morning calm-day veto.

**Controls:** ratio crossing without concentration limit;cost gate OFF;EC2;random
side. **Learn:** whether several agreeing increments are more tradable than a
single already-finished jump,and whether the cost gate accounts for the result.
This differs from EN08's day classifier and EN60's broad trend detector. The
finite ratio/concentration is a descriptive state,not a calibrated jump test.
Minute panel and separately lifted native execution.

## EN350 — Separate directional premium movement from common repricing

**4 cells:** paired-option change window {1,3} minutes × dominance {0.5,1.0}.

On completed minutes,d is the3-minute index direction with F agreement. At each
potential episode choose the nearest available actual ATM strike at the window
start and keep it fixed over that window. Require same-expiry call/put evidence
at both endpoints. Dp=(change_call−change_put)/2,Vp=(change_call+change_put)/2.
A cue is a valid upward crossing of d*Dp >= dominance*max(Vp,0),with d*Dp>0,
and current P2 paying for the **actually traded** option. Rearm after two valid
false readings or a validated direction change,not after missing pair data.
Only buy the selected directional leg;do not trade a straddle or short a leg.

**Controls:** identical eligible moments without the common-premium condition,
Dp-only source,EC2,hashed random veto. Pair age and rejected contracts reported.
**Learn:** whether common premium repricing warns against expensive entries.
Dp is related to synthetic forward information and may duplicate old EN75;Vp
is not identified IV,theta or order flow. Check correlations/aliases before
money. No buyer/seller identification from OHLC/OI is claimed. Minute support is
conditional on aligned real pair coverage;native adds the existing2sec bound.

## EN351 — Handle model disagreement without pretending it is confidence

**4 cells:** one-lot cost hurdle {1.0,1.5} × disagreement action {SKIP,ONE_LOT}.

Use ZERO-drift10/30 forecasts defined in CONTRACT34,selected same j,H=2,d from
3-minute X/F agreement. Both forecasts must exist. Source cue occurs when either
forecast crosses its cost hurdle. If both pass,use normal2500 initial sizing.
If exactlyone passes,the tested action skips or buys onlyone lot of the same j.
No additions. Rearm after both predictions spend two valid minutes below one-lot
cost,or a valid direction change. Unknown model input cannot produce a scout.

**Controls:**10-only and30-only sources with the same feature eligibility,
fixed one-lot and fixed full-size books,EC2. **Learn:** whether disagreement is
useful for limiting exposure or merely gives up big winners again. Do not label
this a calibrated probability,learned confidence or permission to spend10000.
Full minute panel and native execution. Report size/contract effects separately.

## EN352 — Arm winner protection at different meaningful profit states

**6 cells:** arming {PRICE_2X,NET_0.5R0,NET_1R0} × persistence {15,30} seconds.

Standalone contexts B and MG. Replace the experimental extra-profit management
with Stall4 only,15sec cadence;retain all native stops/targets/hard exits. PRICE_2X
is the existing anchor-contract doubling arm. NET arms use actual marked
campaign net after fees and the immutable original R0,never a resized new R.
Once armed,require positive campaign liquidation net and no favorable X progress
over the preceding four elapsed minutes for the tested persistence. Fresh
distinct observations only;gaps reset persistence. A request does not guarantee
its sale price. No unconditional target,runner truncation or profit guarantee.

**Controls:** S15 at the exact same source,size/add policy;unmodified B/MG exits;
hold-value-only contrast. PRICE_2X/15 on B is a declared existing identity.
**Learn:** whether MG can protect a modest winner before a rare doubling,while
recording later runners wrongly cut. Native only;old-year15sec outcomes unavailable.

## EN353 — Require actual profit giveback before a stall sale

**4 cells:** giveback {15%,30%} of peak positive net × persistence {15,30} seconds.

Same B/MG contexts and15sec Stall4 cadence,armed only at anchor-price2x. A sale
requires the index stall,positive current net,and current net below peak net by
the specified fraction. Peak uses only observed executable/proxy liquidation
marks including all recorded fees/positions;external wallet/vault cash is excluded.
Missing quotes cannot update a peak or count toward persistence. Existing stops
and flattening remain higher priority.

**Controls:** S15 with no giveback requirement;giveback-only exit with no stall
condition;native trailing rule. **Learn:** whether conditional giveback keeps a
continuing runner without the unconditional profit-floor failures in EN209/221.
Native only;do not present minute-coarse tests as the same15sec condition.

## EN354 — Exit a damaged thesis, not an ordinary temporary loss

**4 cells:** opposite X damage {1,2} volatility scales × persistence {1,2} minutes.

B standalone;minimum age two minutes,loss at least0.35originalR0. Require
d*(X_now−X_entry) <= −k*Sigma20*sqrt(max(age_minutes,1)),where entry sigma is frozen
from prior data. Additionally both ZERO-drift10/30 forecasts must show negative
incremental value from holding another two minutes. For each model use current
bid plus its prediction,floor future bid at zero,and subtract only the change
in sell fees. Do not charge sunk entry costs again. Both models must exist.
Conditions persist through distinct completed minutes;missing resets them.
Never widen,disable or postpone the original stop/exit while waiting.

**Controls:** B,loss-only,damage-without-models,archived EN334;all retain the
original protective stop. **Learn:** whether stronger thesis evidence saves
losers without cutting the recovered Nov9 winner. If it never acts,report that
before scoring;do not loosen the gate. Minute panel/native minute-clock overlay.

## EN355 — Fresh re-entry after banking, with risk genuinely left over

**4 cells:** reload cap {1250,2500} × wait after confirmed close {0,2} minutes.

B standalone. After an actually filled profitable BANK_ALL29 sale,allow at most
one new campaign from a **new EC2 episode after the sale**. Require X to regain
the closed campaign's directional X peak observed on its policy clock and fresh
F agreement/P2. Never use an unobserved intrabar or post-exit peak.
Do not retain a cue from before the sale or recross a stale price. Apply the
tested reload wait instead of the default five-minute cooldown;ordinary B cues
retain the original cooldown. Preserve the original cutoff,two funded campaigns/day,
pending slots,all daily consumed premium/fees and cash/controller gates.
If no campaign slot or unused authorization remains,do nothing and report why.
Sale proceeds do not restore consumed day risk. No averaging or automatic flip.

**Controls:** B with no reload,the existing runner/native re-entry rules,one-lot
reload at fixed contract convention. **Learn:** whether banking needlessly loses
a renewed trend or a retry mostly buys a fading move again (EN65/276). Minute
panel and native minute-cue execution. A forecast cue cannot precede its inputs.

## EN356 — Reserve parent capacity while adding an independent source

**4 cells:** auxiliary {EC2,MG} × availability {RESERVED,ONLY_WHEN_PARENT_FLAT}.

Use the fixed shared ledger/quotas from CONTRACT34. B's strategy unchanged;the
shared allocation/attempt partition is explicit and may change its opportunities.
Auxiliary
native LEASE exits,no adds,at mosttwo submitted initial orders. ONLY_FLAT requires
no parent position or pending entry at the current cue;skips are not queued for
later. Parent can still act when the auxiliary is open,within its reserved
capacity. Apply the same rule consistently on every date,not only losing years.

**Controls:** B alone,identical idle money/slot reservation,each standalone source,
archived EN338 and shared-vs-independent diagnostic. EC2 minute/native supported;
MG older-year source is UNAVAILABLE. **Learn:** whether extra active dates add
net profit once cash,liquidity,campaign attempts and lost parent winners are honest.

## EN357 — Resolve simultaneous setups with current economics

**4 cells:** arbitration {FIRST_RECEIVED,MAX_NET,MAX_NET_PER_RISK,MIN_DISAGREEMENT}.

Parent B's reserved rights remain unchanged. One auxiliary pool observes exactly
three fixed sources:EC2,EN346:0003(EARLY/ER0.60),EN348:0004(repair75%/two minutes).
Only cues currently available at the same decision clock compete;no future
opportunities or past P&L enter the ranking. All policies use the common candidate
set with both ZERO-drift10/30 inputs available. Rank by one-lot expected net P2
minus costs,that net divided by full one-lot fee/premium reserve,or normalized
10/30 forecast disagreement respectively. FIRST_RECEIVED ties by fixed source ID.
Other ties use source ID;each setup can submit only once. Contract/size/quotas
then follow the same ledger rules,not a different cap for a preferred source.

**Controls:** fixed-priority union,each source standalone,idle reservation,B;
one-lot/native-size views and equal-input coverage. **Learn:** whether observed
economics resolves real crowding better than a profit-trained selector that
chooses cash. If cues never compete,label selector INERT before money;do not
count a new source's gain as proof the ranking learned anything. Minute/native
minute-cue books,with input gaps explicit.

## EN358 — Fixed factorial of the two useful mechanisms and paid additions

**8 cells:** auxiliary MG {OFF,ON} × parent exit {B,S15} × parent A50 add {OFF,ON}.

Native shared book only. Auxiliary always uses its frozen economics/native exits,
no adds;its reserved allocation/submission behavior is EN356 MG/RESERVED. The
parent changes only the two declared switches. OFF auxiliary reserves nothing;
an idle-reservation control isolates allocation. Preserve the original full-loss
cap,fees,liquidity,slots and exits during halts. Native NIFTY onlyNov3/9;other
supplied dates remain separate partial cohorts. No fictitious all-year MG book.

**Controls:** every single component and all interactions from this full2×2×2,
native B/no-add,S15/MG,archived EN338,idle reservation,one-lot view. Baseline
B/noaux/addON is an identity,not a second candidate. Fixed components are chosen
here from completed32/33 evidence;no winners from344–357 are substituted later.
**Learn:** whether earlier profit protection plus independent cost-aware entries
survives shared cash,or whether overlap/fees simply move profit between books.
Report main and interaction effects,not just the largest total. Even a good
two-session combination remains unqualified.
