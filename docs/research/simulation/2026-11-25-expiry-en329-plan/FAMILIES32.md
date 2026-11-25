# EN329–EN338: execution, entries and state-aware management

This is a development specification, not scored financial evidence. Read
[PROTOCOL32.md](PROTOCOL32.md) before implementing. A family is a finite collection
of informative contrasts, not permission for an unrecorded parameter hunt. There
are **62 primary cells** below, plus named controls. Parameter grids are in
grids32.json. Every available cell is reported; aliases and unavailable cells stay
in the record. No threshold is adjusted after seeing money.

## Starting point and what must change

The best same-exposure lead is **B = EN319:0007 = EN327:0006**: L's no-chase stream,
C cost gate, one paid A50 addition and protected capital, with the first of Stall4
and Hold2/u0 exits. Its ordinary NIFTY2026 net is9421.27 versus3962.03 for prior
C+A, but only two improved exits explain that gain. Losses are unchanged. Removing
two best dates makes ordinary total negative. SENSEX and ordinary2025 lose.

The useful new question is not whether higher risk makes a larger rupee total. It
is whether an executable clock, a new entry source, or a better conditional exit
improves net payoff at **matched exposure**, including weaker years and missing
data. Faster action can also cut recoveries and admit extra losers. Finer data
must test that trade-off rather than presume speed is profitable.

Native E03.2, P21, L, prior C+A, B, EN325:0003 and EN327:0009 remain distinct
named references. B is the primary research comparator, not a renamed deployment.

## Common mathematical and execution definitions

X is the latest causally available index observation, F the same-expiry eligible
front future, and O_j the actually selected option. Candle timestamps are interval
starts; a one-second candle ending at t becomes available at t+1second under this
conservative proxy. Preserve timestamp interpretation from source contracts and
test it; no invented feed receipt time. Freshness is age since interval end.

For new subminute features, sample the latest completed observation on a fixed
five-second grid, allowing at most2seconds age. A window requires at least90% of
scheduled samples and no consecutive missing samples; missing increments are
not replaced by zero. Compute changes only between successive valid grid samples.
Features requiring simultaneous X/F/O require all corresponding inputs, otherwise
UNKNOWN. No repeated value beyond the age bound or reconstructed intra-second path.

`sigma_W(t)` is the RMS of five-second X increments in the preceding W seconds,
ending before the evaluated increment. `ER_W` is absolute net X movement divided
by summed absolute changes across the complete eligible window. Zero scale or
denominator is UNKNOWN. Direction d is+1 for bought calls,-1 for bought puts.
No sale opens a short position. All prices/fees/lot rounding are contract-specific.

Each new standalone source runs13:00–15:00, one active/pending campaign, at most
two filled campaigns/day and five-minute post-close cooldown. Initial full-risk
cap2500, no additions, original contract picker, fixed1% original decision ask
limit and native LEASE exits are the source controls. A paired B-exit arm is a
named management control, not silently added to every entry candidate. Limits
never rebase at arrival. All comparisons share the same data eligibility.

Minute economic fits use completed aligned minutes only. Fast current prices may
update a prediction but do not sneak an incomplete minute into the fit. Unit
tests must keep seconds, minutes, variance and cash-per-lot separate.

## EN329 — Separate execution resolution from strategy skill

**Six cells:** order arrival delay{1,3,10}seconds × execution poll{1,10}seconds.

Keep B's **minute decision/event/management intents exactly frozen**. Route them
to the native-second execution adapter. Buy and sell decisions become orders
only after their information exists. A fill requires an actual later observed
candle with the declared price/volume proxy; a minute-open shortcut is forbidden.
Use B's original reference limit, cash, fee identity, addition age and hard exit.
The poll changes routing opportunities, not the number of policy confirmation
reads. A failed sale remains pending; a new entry halt cannot halt exits.

**Controls:** original minute replay; minute decisions with second execution;
second marks with original fill times. This three-way decomposition attributes
changes to entry fills, exit fills or valuation. Compare received depth only on
an actually overlapping recorded day; the new ZIP has no depth. Where the parent
contract is outside the archived42-option strip, report NO_CONTRACT_EVIDENCE.

**Before money:** exact intent IDs/directions/times must match the frozen parent.
Prove delays cannot fill earlier, execution polls cannot multiply confirmation
counts, a consumed observation cannot be reused as fresh depth, and a next-minute
high cannot set the previous minute's fill. Record requested versus observed
liquidity; one-second volume remains a participation proxy, not an order book.

**Useful failure:** if the historical lead disappears at executable clocks, stop
calling management gains realisable. If it survives, later signal families have
an honest execution baseline. This family is an engineering/economic bridge,
not six new predictive signals.

## EN330 — Short admission confirmation inside the original no-chase price

**Six cells:** wait{0,2,5}seconds × confirmation{X_ONLY,JOINT_X_OPTION}.

At an existing B entry intent t0, freeze contract, direction, underlying reference
and1% limit. For wait>0, do not buy immediately. At the first eligible observation
at/after t0+wait, within t0+10seconds, require d(X_now−X_t0)>0. JOINT also requires
O_now>O_t0. Place at most one marketable order from that confirmation; the fixed
limit remains anchored to t0, not to the new price. Wait0 delegates **exactly** to
the immediate reference, regardless of confirmation label, and is a declared alias.
Expired/refused intent is consumed for that episode; no minute-later chase retry.

**Controls:** immediate entry; same wait with no directional confirmation; a
fixed-seed side diagnostic at the same eligible clocks. Track missed original
winners, refused losers, changed fills and delayed entries separately. Two-second
candles cannot support subsecond claims.

**Why revisit:** minute-delayed confirmations previously lost winners. This asks
whether a much shorter observable test can reject bad arrivals while preserving
the cap; it does not repeat EN276's minute-later retry or EN306 signal memory.

**Before money:** map every delayed intent to its original ID/limit; prove no new
event, rebase or risk refund. If none can still fill inside1%, record that fact
without widening the cap. **Useful failure:** confirmation costs more tails than
it saves; retain immediate no-chase entry rather than endlessly adding filters.

## EN331 — A new subminute persistent-move source

**Six cells:** directional window{30,60,120}seconds × standardized move{1.5,2.5}.

Independent of L's event list, sample every5seconds. Let
`Z=d*(X_t−X_(t−W))/(sigma_180(t)*sqrt(W/5))`, where d is the W-second net direction.
Require Z≥h, ER_W≥0.60, d(F_t−F_(t−30))>0 and two successive eligible five-second
reads with the same d. Emit once per episode; rearm after ER_W<0.45 on two valid
reads or after a direction reversal followed by its own new confirmation. Do not
emit repeatedly because an order was refused. Contract choice uses the current
observed chain, not the opening ATM or future-best strike.

**Controls:** underlying-only trigger, same-clock random side, old minute impulse
and EN314 persistent-level source, one-lot and native-size views. Native exits
versus fixed B management separate entry economics from exit improvement.

**Why different:** EN314's minute-level source and EN241's impulse-conditioned
trend have already failed/qualified limits. This is a finer event-clock hypothesis,
not evidence those results were wrong. Sparse F/O can make it unavailable.

**Before money:** compare complete event-ID maps to all failed relatives; count
novel clocks, episode resets, gaps and affordable actual contracts. Resampling the
same frozen fine path to minutes must explain each newly visible event. Future
path perturbations must not change past triggers. **Useful failure:** the apparent
fast opportunity fades or is already priced into the option; speed alone is not alpha.

## EN332 — Failed excursion followed by accepted opposite movement

**Six cells:** excursion{0.5,1.0}one-minute X noise × acceptance{5,10,20}seconds.

At13:00 initialize a past-only five-minute range. Freeze that range and
`sigma_180*sqrt(60/5)` when X first exceeds its high/low by the selected excursion.
The excursion side is s. A candidate reversal exists only if X returns inside
the frozen range within30seconds, then remains inside for the acceptance duration,
with two valid reads showing d=−s index change over the previous10seconds and
same-side30second futures change. Enter only on the final acceptance observation.
Cancel on another outward range break, missing confirmation input, or30seconds
without acceptance. Rearm after this episode ends and a fresh five-minute range
is established; no overlapping excursion candidates.

**Controls:** continuation side at exactly those clocks; simple fade at initial
breach; random side; EN317 and EN244 historical relatives. This is a long call or
long put, never a short option/range-selling strategy.

**Before money:** toy persistent breakout must not be faded; V paths cannot enter
at the unobserved top; missing data cannot count as time spent safely inside.
Timestamp the frozen boundary, breach, reentry and acceptance separately.

**Useful failure:** accepted reversals still do not cover option costs. Do not
relax it into unconditional sideways scalping. A sideways index is not itself an edge.

## EN333 — Local option economics that permits curvature

**Six cells:** model{LINEAR30,QUADRATIC_RIDGE1,QUADRATIC_RIDGE10} × cost hurdle{1.5,2.0}.

Use existing L directions/clocks first, with no additions. For the selected
contract, use the preceding30 aligned completed one-minute changes, requiring
at least24 valid changes and a full-rank design. LINEAR30 fits the zero-intercept
option response to X. Quadratic models fit `deltaO=a+b*deltaX+c*deltaX^2`, using
past-only feature standardization, intercept unpenalized and fixed ridge penalty1
or10. Record coefficients, scales and condition number. A vanished feature is
UNKNOWN, not a fitted constant that passes every gate.

Predict a two-minute response from the frozen observed three-minute X velocity
and past one-minute X variance:sum two one-minute forecasts with
`E[deltaX^2]=m^2+variance`. LINEAR uses the same m and information set. Clip the
forecast X increment to±3 historical standard deviations; missing/zero scale is
UNKNOWN. Require predicted gross gain on one actual lot≥h times its current
round-trip spread proxy and both order charges. Preserve the fixed original
no-chase limit. This is a reduced-form response model, **not** measured gamma,
implied volatility, a known future move or a fair-price arbitrage.

**Controls:** archived C10, matched LINEAR30, naive past option mean and cash;
leave-one-expiry-out descriptive diagnostics on exposed history; strictly earlier
days only for any cross-day calibration. No new-data model selection by best P&L.
Conditional forecast errors and net payoff calibration precede any claim of skill.

**Why revisit:** previous linear/payoff models mostly chose cash; cheap options
have nonlinear payoffs. Test that omission directly rather than assume another
model is smarter. **Useful failure:** curvature estimates are unstable or merely
add optimistic convexity; retain the simpler C and reject the model.

## EN334 — Cut a wrong trade only after joint economic and price damage

**Six cells:** net campaign loss{0.20,0.35}of original R0 × persistence{2,5,10}seconds.

On B's existing entries, before its profit-management state is armed, require
both (a) current full-liquidation campaign P&L after actual/proxy sell charges
≤−q*R0 and (b) d(X_now−X_decision)≤−0.5*sigma20_minute*sqrt(elapsed_minutes).
Freeze sigma and R0 at the original decision/entry contract; additions do not
reset either. Conditions must remain valid for the selected elapsed duration
with at least two distinct observations. Missing inputs reset confirmation.
Request a full campaign exit; native stops and hard close always retain priority.
Neither a stop nor a profit floor is a guaranteed fill.

**Controls:** native B; premium-loss-only at the same damage/persistence; immediate
stop-touch diagnostic; old EN11 faster-stop result. The one-lot bid proxy cannot
be described as full-size liquidation unless the execution model supports it.

**Before money:** enumerate times this acts before a native exit; show potentially
saved losers **and** winners cut before recovery. If the native stop always acts
first, mark an alias instead of lowering thresholds. **Useful failure:** the
faster cut destroys recoveries; keep the native stop and change entries instead.

## EN335 — Evaluate profitable deterioration at the right clock

**Six cells:** evaluation cadence{5,15,30}seconds × adverse persistence{15,60}seconds.

Replace only B's extra FIRST_TRUE observation cadence, preserving the two economic
arming conditions:Stall4 after option doubling;Hold2 after age≥8minutes and current
gain≥50%. Do not arm them earlier merely because there are more array rows.
Keep four-minute index progress and two-minute hold horizon in **elapsed time**.
Fit Hold2's response on the original completed-minute information set;current
observed X/O may update the prediction, but no incomplete-minute fitting.

Evaluate the same nonpositive-progress/negative-incremental-value predicates on
the selected cadence. Require continuous adverse evidence for the persistence
duration and at least two valid reads;missing data resets it. Sell on the first
qualified predicate. Native safety and pending sells have priority.

**Controls:** B's original two minute-spaced reads; execution-only EN329; each
predicate alone. Test every winning campaign and every cut recovery, not just
March2/September1. A universal high-water stop that previously cut the tails is
not quietly reintroduced.

**Before money:** explicit time-unit/arming parity,one-lot and multi-lot cases,
zero progress,stale gaps,restart mid-persistence and no order before confirmation.
**Useful failure:** more frequent observations convert noise into false exits;
the slower parent management remains justified.

## EN336 — Add only when the next lot has incremental economic value

**Six cells:** gain trigger{0.25,0.50,0.75}original R0 × marginal-value gate{OFF,ON}.

Keep B's source, contract and FIRST_TRUE exits. One paid same-strike lot at most,
cap2500, all cash/reserve checks intact. GateOFF is the matched old-style trigger.
GateON applies B's **existing linear response**, not the retrospectively best
EN333 model, to the actual add ask/bid. Forecast only to the shorter of2minutes,
the currently scheduled lease deadline and hard exit. For the actual one-lot
quantity q,calculate `V=q*(current_bid+forecast_change-current_ask)-buy_fee-sell_fee`;
the sell fee uses the nonnegative forecast bid. Require V at least the current
one-lot round-trip cost. The ask-minus-bid spread is already inside V and must
not be deducted twice. Sunk fees of existing lots are excluded.
Missing/expired lease deadline means no add,not an assumed fresh eight-minute lease.

**Controls:** no-add B,matched upfront exposure when genuinely affordable,all
three ungated triggers and old early-add references. Preserve original group age,
R0,remaining day authorization and exit-order reserve. No averaging into losers.

**Before money:** prove at least one gate can change an eligible add;otherwise
report its inertness and stop the new claim. Count whole-lot affordability,which
made earlier ATM/scout variations identical. **Useful failure:** profit-gated
adds buy already exhausted moves or a redundant gate never acts;return to the
simple paid addition rather than call extra conditions intelligence.

## EN337 — More opportunity hours using the strict stream

**Six cells:** entry window{09:45–11:00,11:00–12:30,12:30–13:00} × C10{OFF,ON}.

Use L's **unchanged** h3/gate0.60/no-chase event source in the named half-open
entry window, native LEASE management, cap2500, no adds. Warmup begins only when
actual data exists and must meet the original21-minute requirements. The clock
starts from the full session; do not reset its detector at each tested window.
Stop accepting entries at that window's end;normal exits continue. This is not
the EN44 opening-range retest and does not use the rest of the day's high/low.

**Controls:** same stream13:00–15:00 on the same complete sessions;fixed-time
random side with matched affordability;one-lot view. Every requested older year
without morning chains is UNAVAILABLE,not zero profit or proof of robustness.

**Before money:** count raw episodes,priced/affordable contracts,coverage and
funded campaigns. Opening options may be too expensive;do not choose future-cheap
strikes or lower gates to fabricate activity. **Useful failure:** additional
hours offer no affordable positive-expectancy opportunity;the afternoon constraint
is economically justified rather than a missing scanner feature.

## EN338 — Combine fixed components without sacrificing the parent

**Eight cells:** auxiliary{NONE,MICRO331,MORNING337,BOTH} × loss overlay334{OFF,ON}.

All component identities are fixed now,not chosen after their P&L:
MICRO331=W60,h2.5;MORNING337=09:45–11:00,C10ON;loss overlay=q0.20,persistence5sec.
Parent B remains2500 initial plus its one paid2500-cap add and original FIRST_TRUE.
At day start,reserve up to5000 of actual daily headroom for parent requests;allocate
the auxiliary at most2500 and only from remaining headroom. Unused parent quota
cannot be borrowed later. Both auxiliary streams share that2500 daily allowance,
at most one auxiliary live/pending campaign;morning clock precedes micro naturally.
At most one parent plus one auxiliary may be live,with one shared cash/fee/risk
ledger. Every fill consumes nonrecyclable authorization. Exits always remain live.
The loss overlay applies to parent campaigns only;auxiliaries retain their named
source's native exits. This scope cannot be expanded after the score.

Report both exact protected and exact legacy controllers,plus standalone streams.
Reserved same-day quota does not guarantee identical parent trades in a continuous
wallet:earlier auxiliary losses can shrink a later day's cash. Report those causal
displacements explicitly. A hindsight sum of independent books is forbidden.

**Eligibility before financial combination:** every component must be technically
available and have at least one non-alias action under counts. If not,retain the
combination as INELIGIBLE/ALIAS rather than swap in a different winner. Evaluation
still reports weak components;they are not automatically nominated or given risk.

**Useful failure:** mixing individually plausible components consumes capital or
cuts shared tails. Keep the standalone lead;the result teaches portfolio economics
rather than hiding a loss behind a summed best-day table.

## What these ten slots should settle

EN329 isolates whether achievable execution preserves the lead. EN330 tests
confirmation without price chasing. EN331/332/337 add distinct causal opportunity
clocks and hours. EN333 asks whether a specific omitted response shape matters.
EN334/335 target wrong-trade damage and profitable deterioration separately.
EN336 prices the **next** lot rather than assuming observed gain is confidence.
EN338 tests the combined cash path without taking the parent's slots for free.

No paper cited in [SOURCES32.md](SOURCES32.md) establishes these parameters or a
profitable Indian expiry strategy. They are testable engineering/economic
hypotheses. Success means better verified net payoff and tolerable risk on new
evidence;an honest negative result is useful only if it rules out its specific
mechanism,not if it is relabelled as another near-win.
