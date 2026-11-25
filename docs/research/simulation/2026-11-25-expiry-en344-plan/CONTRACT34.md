# Common definitions and implementation contract

## Names, source independence and clocks

B means frozen EN319:0007 / EN327:0006: L entries,C10 economics,A50 paid addition,
PROTECTED cash,Stall4/Hold2 FIRST_TRUE. B is a research comparator,not renamed
deployed E03.2. MG means EN342:0002,micro30/h1.5 with the actual-contract cost
gate. S15 means EN340:0001,the isolated armed Stall4 exit at15sec cadence and
15sec persistence. All three have frozen32/33 source and archived results.

X is index,F front future,O_j the selected long option;d=+1 buys a call,d=−1 buys
a put. None opens a short. Primary new entry sources344,346–351 and355 use
completed one-minute inputs,not a fictitious minute approximation to MG. Their
minute source maps may be lifted to the supplied native tape for execution
sensitivity,retaining the same source clocks. MG remains native-only. Financial
parity across minute/native fills is neither expected nor forced.

Lifted native execution carries the original minute source's selected j,
forecast,input clocks and absolute decision limit;it does not repick or rebase
them from later ticks. Newly available execution evidence can refuse an order,
not rewrite its original source signal. MG uses its own frozen native source.
Both paths must distinguish stale execution input from a genuine no-fill.

Retain32's native raw interval start c,completed c+1,conservative observation c+2
clock,with actual later eligible execution. Native inputs may be at most2sec old
under the existing historical-observation-age definition. It is not feed receipt
age. Minute features require actual aligned completed minute evidence;do not
carry missing minutes as zero returns. Source windows run13:00–15:00,existing
15:14 flattening request remains. No invented after-close fills.

Run detectors over available causal warmup before13:00;do not reset them at
13:00 or a tested window boundary. Emit only eligible in-window events. An
UNKNOWN input never counts as a negative reading or rearms an episode. A new
episode requires the explicitly observed reset. Report first eligible time and
missing warmup for every date. Incomplete requests cannot become zero-trade days
for qualification. No same-candle-open trade after observing that candle's close.

## Actual-contract economics P(H)

Use the exact frozen33 response boundary for the actual selected j:10 prior
aligned option/index changes,fit ending before the current minute,at least80%
valid changes,through-origin beta,nonpositive median residual drift,3-minute
current velocity clipped at3 prior standard deviations. The implementation
must prove equality with run33.response(W=10,MIN_NEGATIVE) at H=2. P(H)=H/2 times
that response. No new quadratic fit,implied gamma or calibrated probability.

Let A and Bq be the current executable ask/bid evidence,or their explicitly
labelled frozen bar-spread proxies,L one lot,and
C1=(A−Bq)L+buy_fee(A,L)+sell_fee(Bq,L).
The economic gate passes when P(H)L >= 1.5C1. Record both sides of this inequality.
It is a forecast,not a guaranteed edge. Use one-lot cost consistently;the failed
quantity-sized cost gate is not revived. Whole-lot sizing/reservations still
account for every actual share and every possible sell-order fee.

Every economic **crossing** compares current and predecessor values for the
same current selected j,both computable from already available history. Never
compare the old picked option's ratio with a new option's ratio and call the
selection jump a signal. First-valid/missing values cannot create an upward
cross. Episode state is direction-based;changing contract does not rearm it.
Two-reading reset counters cannot carry across contract IDs. The paired-option
crossing in350 similarly computes its predecessor with the same frozen K.

Choose the contract once,using the same frozen original picker,initial2500 cap
and actually available cash. Evaluate economics for that exact j. Do not test
a favorable contract and buy a different one. If size is reduced to one lot,
keep j fixed;do not quietly move strikes. One-lot and native-size views must
both be reported. Native book depth is unavailable for the supplied candles;
synthetic spreads and volume participation remain conditional assumptions.

P2 refers only to this H=2 pricing test. EC2 is a distinct new **source**:the
EN344 economic-threshold event with H=2 and futures agreement ON. P2 is not a
requirement that every other source enter only at an EC2 event. This distinction
prevents all new sources from merely becoming subsets of the same few entries.

## Default source book and episode contract

New standalone sources start with initial2500 cap,no adds,one active/pending
campaign,at mosttwo funded campaigns/day,five-minute post-close cooldown and the
existing absolute six-buy ceiling. Keep the inherited native LEASE stops/exits
as matched source control;B management is a separate control. A missed limit
does not produce a free retry or a rebased reference. New setups may generate
new decisions only after their declared causal reset. Raw source states do not
depend on whether the old book happened to fill.

EN355 is the explicit cooldown exception:its reload uses the tested0/2-minute
wait after a confirmed profitable close,instead of stacking it on the normal
five-minute cooldown. Ordinary B cues retain their five-minute rule. Both roles
still share one active/pending position,two funded campaigns and all risk gates.

The default limit remains1% above original decision ask. Forecast-triggered
orders in345 are the explicit exception,with a fixed absolute economic ceiling
and maximum2% headroom. Their independent equal-deadline1% controls are required.
Pending cash and slots count;all exits stay operational during entry halts.

## Additional feature definitions

r_t=X_t−X_(t−1). Sigma20 is RMS of the20 strictly prior minute increments,at
least16 valid adjacent changes;zero/insufficient scale is UNKNOWN. A20-minute
scale used at t excludes r_t. ER_W=abs(X_t−X_(t−W))/sum(abs(r)) over that W-minute
window,requiring actual adjacent values;zero denominator UNKNOWN.

For349,v3 is the mean squared last3 returns;v15 the mean squared15 preceding
returns,ending before those3. Concentration=max(last3 r²)/sum(last3 r²).
These are finite descriptive features,not a formal statistical jump test.

Forecast disagreement in351/354 uses ZERO-drift10/30 forecasts with the exact
frozen33 endpoints/clip/H=2. Both must exist. In351 they are model alternatives,
not a probability/confidence interval. In354 entry charges are sunk:the hold
comparison subtracts only the change in sell fees,not entry spread/buy fees again.

## Cash and shared source quotas

Start30000 own cash;full-premium-plus-all-order-fee daily consumption at most
10000 and within inherited cash/one-third-cash/controller constraints. Preserve
the22000 nondecreasing protected floor and25% profit-peak ratchet plus50% peak
profit sweep. Initial authorization is8000,not mandatory10000 spending. Preserve
LEGACY as a separate matched controller. No reset,top-up,borrowing,short option,
averaging into losers or recycling sale proceeds into consumed daily risk.

Composition356–358 uses the already-corrected338 reservation discipline. If
actual daily authorization is D,auxiliary limit=min(2500,max(0,D−5000));parent
gets D−auxiliary,not a hard5000 cap. Parent has two initial submission slots
reserved plus its paid additions;auxiliary at mosttwo initial submissions,no
adds. Shared absolute six buys stays. Exits precede entries,parent precedes aux;
liquidity capacity is consumed once across both streams and survives restart.
Use an idle-reservation control to isolate partitioning from auxiliary profits.

When no auxiliary is enabled,no money or attempt quota is withheld:the parent
keeps its original global submission rights and full D. With an enabled auxiliary,
the fixed two-parent/two-aux initial attempt partition can itself block a later
parent retry. This is a real allocation cost,not "unchanged opportunity";the
idle-reservation control must impose the same partition and disclose it. In358
this OFF behavior is required for the declared B/S15 identities to be valid.

Source collisions/positions,pending orders and same-contract exposure remain in
the actual shared ledger. Do not sum two separately funded experiments and call
it a portfolio. Identical same-time parent/aux cues favor parent;record the
skipped auxiliary rather than duplicate the intended position. Partial fills
and unsettled carry cannot silently reset the next day to a fresh flat account.
