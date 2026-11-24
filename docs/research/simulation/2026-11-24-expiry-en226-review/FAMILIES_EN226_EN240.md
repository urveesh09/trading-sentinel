# EN226–EN240: opportunity generation, net payoff and adaptive management

Design only, November 24, 2026. **15 families, 97 proposed configurations plus
controls. No new cell has been implemented, scored, nominated or deployed.**
Read `REVIEW22.md` first. Each family must answer a falsifiable question, not
produce a favorable number at any cost. Grids below are finite; do not cross
all families into an enormous search or add five unregistered families.

## What changes about this round

Earlier rounds extensively managed the same 37 funded NIFTY campaigns. This
round starts before the cached plan list and treats the decisions separately:

1. Is there a new observable price event worth considering?
2. Does an affordable option express it with sufficient net payoff?
3. Is entering now preferable to waiting or staying in cash?
4. Does subsequent evidence justify holding, adding or selling?

This is what 'smart and flexible' means operationally: actions change with
causally observed context, costs and remaining capital. It does not mean ignoring
constraints, changing a strategy after seeing a losing day, or predicting every
price move. Sideways days can still rationally produce no purchase.

## Shared implementation contract

### Accounting, clocks and evidence

- Start with 30,000. Day commitment is at most min(10,000, one third of free
  spendable capital, the unchanged controller allowance). Full premium, buy
  fees, pending buys and worst permitted sell-fee escrow consume the commitment.
  No margin, naked shorts, borrowing, top-ups, stop-loss credit or recycling
  spent premium. Keep the 50% new-high sweep and the vault unavailable for risk.
- Keep corrected round-21 fee/inventory/partial-sale/cash/restart accounting.
  Pure strategy functions feed a versioned adapter. All changes OFF must replay
  the archived parent exactly. Do not edit frozen studies or Production.
- Retain maximum two funded campaigns and six buy submissions per expiry unless
  a separately frozen future study explicitly changes them. Initial cap is
  2,500 except EN226/EN232's declared cap arms. Entry halts always leave exits active.
  At most two additions; pending/partial orders count toward all limits.
- Time is exchange-local IST using dated session/expiry metadata, not assumed
  Tuesday/Thursday constants. New minute entries run 13:00–15:00, last admission
  strictly before 15:00, hard liquidation decision no later than 15:14. Earlier
  exchange closes override these. No synthetic sale after contract trading ends.
- For the entry-only families, inherit a single fixed safety/exit template:
  the parent's NIFTY EARLY rule for new NIFTY entries at all times, SENSEX CROSS
  rule for SENSEX, **no additions**, no time-of-day switching. Store full effective
  rule fields in the registry. The original LEASE book remains a separate control.
  This deliberately avoids rewarding a new entry with a different late runner.
  Also report fixed 3/6/12-minute counterfactual exits as named diagnostics,
  never pick the best horizon retrospectively. Hard safety still takes precedence.
- Decisions use completed, contiguous observations; fills use later executable
  observations. Preserve observation-start/end/receipt/decision/intent/arrival/
  fill clocks. Minute next-open parity is a model, not measured zero-latency
  execution. Actual packet tests may not interpolate minute OHLC into ticks.
- Missing index/future/chain, stale data and genuinely absent contracts are
  separate statuses. Do not forward-fill a change into a timely signal. No
  price-only fallback for an unavailable OI or depth feature.
- Keep a normalized 65/20-unit parity panel explicitly labeled. Add a separate
  dated-instrument/fee panel when verified metadata exists; otherwise mark that
  fidelity unavailable. A current lot size applied backward is not a historical
  operational reconstruction. All references use identical metadata and costs.

### Common features and model limits

Let X be the index close, F the liquid matching future, and d be +1 for a call
or -1 for a put. Let sigma_X,t and sigma_F,t be RMS of the **20 contiguous
one-minute changes strictly before t**, computed separately. Require all 21
levels and positive scale; no future observations or cross-index scale mixing.
Use points consistently. A feature may freeze this scale at its event inception.
All lookbacks below require actual contiguous coverage.

`ER_W = abs(X_t - X_(t-W)) / sum(abs(diff(X_(t-W:t))))`, with zero path giving
zero. This is causal path efficiency, not a calibrated win probability.
Fixed ranges exclude the observation whose crossing triggers the event.
The candidate contract universe is the actual expiring chain: ATM and up to
four strikes on either side where present, respecting option kind. Do not drop
a session simply because one desired strike is absent; report partial coverage.

Keep a broad candidate table independent of the admission ledger. Sample one
minute per candidate episode for model labels or weight each episode/day equally;
thousands of overlapping minutes are not thousands of independent expiry bets.
The episode definition, including reset and cooldown, is part of the freeze.

For learned families use at most these eight predeclared features: signed
3-minute X move/noise, signed 10-minute X move/noise, ER_10, signed 3-minute F
move/noise, decision-time option moneyness in strike steps, time to hard flat,
round-trip cost/premium, and 3-minute signed option premium response. Missing
required features means unavailable, not imputed confidence. OI is tested
separately, not quietly appended. Standardization is fitted on training only.

Fit expanding chronology with the first 60 completed expiry sessions as warmup,
update only every ten completed expiries, and use only fully matured outcomes
known before the next test batch. Keep indices separate. Report both elapsed
sessions and funded trades. Purge overlapping outcome windows; keep entire
sessions in one split. The historical outer batches remain **exposed development
evidence** because earlier researchers already inspected the dates.

SENSEX currently has only 63 primary sessions: a 60-session training warmup leaves
three test sessions. Learned SENSEX components are therefore support-limited,
not eligible for nomination from this archive. Keep mechanical/forecast diagnostics
and report the limitation instead of silently borrowing NIFTY coefficients or
lowering the warmup after seeing results. Earlier fixed-rule families do not need
this training warmup.

### Before money and after money

- Phase zero reports every predicate, each failed gate and intersections; raw
  episode days; contract coverage; affordable one-lot counts; intents; rejects;
  fills; partials; reset/collision counts; rounding; and every subcomponent's
  activation. List aliases. Do not equate one changed path with adequate support.
- Revisions after counts must be logged, bounded and frozen again before money.
  After money, a changed rule is a new trial. Never overwrite original results.
- Entry alpha is first assessed at a common one-lot/capped exposure **without
  additions**. Then run actual whole-lot funded wallets. Publish matched-exposure
  controls for cap/risk variants: larger risk is not entry skill.
- Benchmark native E03.2, EN187:0012, P21, NO_ADD and cash, with the same execution
  contract. Separate original-capital references from matched-capital comparisons.
  P21 NIFTY's 58,691 independent / 59,109 continuous is not spendable cash.
- Publish ordinary/adverse/severe costs; delayed initial-only, adds-only, joint
  and exits; rejected-order and partial-fill handling; indexed archive hashes;
  independent event cash/fee reconstruction; deterministic restart and reruns.
  One-minute delay is a severe bar stress, not a measurement of seconds.
- Show net, gross, costs, profit factor, marked drawdown, worst expiry, tail loss,
  active/cash/missing days, whole-lot blockage, calendar batches, covered 2026,
  each index, and results without top one/two days. Report opportunity precision
  and recall on causal episodes, not simply number of trades or hindsight peaks.
- Retain round-21 screens verbatim as a **legacy comparison**, not retroactively
  relaxed. For new entry research show a risk/return frontier separately. A
  larger-profit/higher-drawdown cell is a risk trade-off, not a qualified successor.
- Before implementation freeze additional entry-screen support at >=30 funded
  campaigns over >=20 sessions and >=2 years, positive matched-comparator adverse
  increment and continuous net, no worse marked drawdown or mean worst-decile
  session loss, nonnegative last-40 and covered-2026 increment, positive increment
  after removing its two best improvement days, >=2/3 positive immediate parameter
  neighbors, and >=90% retention of independent campaigns in the continuous book.
  Record full-book 2026 profit separately; a less-negative year is not a positive
  year. New execution hypotheses instead require sufficient packet episodes and
  clocks; missing history is NOT_TESTABLE, not a statistical FAIL.
- No historical cell is qualified here. A development shortlist can contain at
  most two distinct mechanisms for a separately frozen prospective study. Do not
  replace a qualified decision with the best old-data statistic. Cluster uncertainty
  by expiry/session (calendar week for combined indices), log the entire search,
  calibrate null procedures with skew and dependence, and make no significance
  claim if calibration fails. No bootstrap erases prior exposure.

For opportunity coverage, predeclare the target as positive net return under
each named fixed 3/6/12-minute safety-constrained policy, priced at later
executable observations. Report each target separately. An ex-post maximum over
all strikes/times may be shown only as an oracle upper bound and cannot become
the live signal, selection criterion or claimed achievable recall denominator.

## Family index and finite grids

| Family | Question | Cells |
|---|---|---:|
| EN226 | Are cached price/risk gates hiding otherwise eligible entries? | 6 |
| EN227 | Can sequential innovations identify an impulse earlier? | 6 |
| EN228 | Does acceptance outside a level distinguish continuation from a spike? | 6 |
| EN229 | Can a failed move create a separately tradable reversal? | 6 |
| EN230 | Can causal swing events pay option costs on rotating days? | 6 |
| EN231 | Does OI add information beyond the same price context? | 8 |
| EN232 | Which affordable contract/quantity expresses the signal best? | 6 |
| EN233 | Can a payoff model distinguish small correct moves from paying trades? | 6 |
| EN234 | Can a causal stay-versus-exit model reduce giveback without cutting tails? | 6 |
| EN235 | Does context-weighted add size reduce transient-move losses? | 6 |
| EN236 | Can conditional repricing capture runners without a universal size penalty? | 6 |
| EN237 | Does sampled flow forecast a future interval after costs and latency? | 6 |
| EN238 | Do new setups improve a shared wallet without displacing the main winner? | 6 |
| EN239 | Does a persistent state router beat the same fixed setup mixture? | 9 |
| EN240 | Do independently useful entry/contract/management components cooperate? | 8 |
| Total | Configurations, excluding controls and duplicate references | **97** |

## EN226 — Decouple signal generation from contract affordability

**Grid: initial premium-and-fee cap {1,250; 2,500; 5,000} × contract selection
{original picker; nearest affordable to ATM} = 6.**

Export raw parent direction before `data18.plans`' contract pick. Retain all
actual strategy, timestamp, freshness and entry-window conditions. Pick against
the declared cap, pending reservations and actual wallet at that decision, not
the cached 2,500 eligibility list. Nearest means minimum absolute distance to
current ATM; tie-break lower round-trip cost then strike. Missing/unauthorized
data cannot be solved by assuming an option exists. Preserve the native
research signal list separately for exact parity.

Run these initially without adds. Decompose every new trade into a changed
signal, newly affordable contract, changed quantity or recovered fill. Publish
one-lot and matched-premium controls, including the old cache and an independent
picker with identical cap. This is a deliberate research contract change, not
a claim that the parity-preserving cache was a bug.

**Learning:** how much inactivity is intentional signal selectivity versus
contract/capital coupling. If almost no new direction days appear, this family
has answered its question and entry generation remains the main task. A higher
cap cannot be called smarter if it merely scales the same winners and losers.

## EN227 — Sequential impulse-onset admissions

**Grid: standardized cumulative threshold h {2,3,4} × drift allowance
k {0.10,0.25} = 6.**

At each completed minute form z_X=(X_t-X_(t-1))/sigma_X,t and the equivalent
z_F. Maintain directional accumulators separately for X and F:
G_plus=max(0,G_plus+z-k), G_minus=max(0,G_minus-z-k). Reset at 13:00,
after missing/noncontiguous input, and after an admitted episode. A new call/put
episode occurs on the **first crossing** where both same-direction accumulators
reach h. Ties, or both directions simultaneously eligible, mean no entry.

No OI, ADX or inherited E03 trend-strength gate. Choose an affordable contract
with the original picker at 2,500 and test the fixed entry-only exit contract.
The episode cannot retrigger until both relevant accumulators fall below h/2
and at least five complete minutes have passed. No reset based on eventual P&L.

**Controls:** fixed 3-minute normalized momentum at matched trigger count using
training-only thresholds; same-time opposite/random side; raw E03 entries;
initial-delay arms. Never normalize using the move being detected.
**Learning:** whether identifying *onset* improves timing, unlike loosening a
late trend gate or adding further confirmation after a premium has jumped.
Noise-triggered turnover and after-cost losses are decisive negatives.

## EN228 — Breakout acceptance versus a one-observation spike

**Grid: required completed closes outside a frozen level {1,2} × maximum
extension {0.5,1,2} event-noise units = 6.**

Freeze the prior 10-minute X close high/low and current noise **before** the
first close crosses it. A corresponding futures range must be crossed in the
same direction. Require the declared consecutive closes outside both frozen
levels; never move the level to make an entry pass. At admission the X distance
from its boundary must be within the extension cap, so the strategy can decline
a now-overpriced chase. Episode expires after four completed observations or
an X/F return inside the range. Re-arm only after five inside observations.

**Controls:** buy the first crossing, buy after the same elapsed delay without
the acceptance test, and side/time matched controls. Show separately accepted
continuations, rejected spikes, late expensive misses and foregone large winners.
**Learning:** whether actual time spent beyond a level predicts continuation
better than the extra latency alone. This revisits failed second-push ideas with
frozen levels and explicit delay/extension controls; it is not assumed novel alpha.

## EN229 — Failed-continuation reversal as its own opportunity

**Grid: preceding impulse size {2,3,4} frozen noise units × opposite
confirmation {1,2} completed observations = 6.**

At an EN228-style first crossing freeze the level/noise; independently observe
the ensuing move for up to six minutes, whether or not a trade was bought.
If its favorable excursion reached the declared size, then X and F return
inside their original ranges and both make an opposite move of >=1 frozen
noise unit from the post-crossing extreme, arm the opposite direction. Require
the declared observations in that opposite direction, then buy the opposite
option at a later observation. Expire the reversal opportunity after three
minutes. No unconditional flip after a loss, no averaging down, no short option.

Test standalone before combining. Opposite positions cannot overlap; a filled
exit must precede a new entry, with its fees and shared commitment intact.
**Controls:** same-time continuation, first pullback only, and random/opposite
direction. **Learning:** whether 2026's large failed moves leave a recognizable
reversal *after* evidence arrives. If the move is over by then, record the
latency/payoff shortfall rather than retroactively buying at the extreme.

## EN230 — Cost-aware directional-change swings on rotating paths

**Grid: reversal size {1,2,3} frozen noise units × target policy
{fixed prior range midpoint; next directional-change event} = 6.**

Use causal running extrema from 13:00. On a reversal of the declared size from
the last extreme, create a directional-change event; the earlier extreme is
only confirmed **now**, never tradable retroactively. Freeze the prior 30-minute
close range/midpoint and noise at event time. Admit only inside that prior range
when ER_10<=0.25 and there is no EN227 central impulse signal. Calls require
a midpoint above current X; puts require one below. If the one-lot option cannot
pay its modeled round-trip cost under a one-noise-unit favorable scenario, skip.
Use EN232's declared response estimator for this scenario, with uncertainty and
availability reported, not an assertion that the scenario will occur.

Midpoint target exits on its later observed crossing. The alternative exits at
the next confirmed opposite directional-change event. Both retain original
safety, max 12-minute holding time and hard flat. Five-minute cooldown; no
automatic back-and-forth churn and maximum two campaigns/day.

**Controls:** old range midpoint strategy with identical cost/size, unconditional
directional changes, fixed-clock matched entries, and the same causal events
without cost gating. **Learning:** does waiting for a completed swing plus an
economic-distance requirement overcome the earlier failed range studies? A
sideways underlying need not offer a profitable long-premium swing.

## EN231 — OI information after controlling for price and time

**Grid: OI representation {level imbalance; OI change imbalance} × stance
{agreement; opposition} × window {3,10 minutes} = 8.**

Use the union of EN227 central and EN228 central episodes, plus E03 episodes
as a separately reported stratum. Freeze the contract set at episode inception:
ATM and two actual strikes on either side, paired calls/puts; exclude the traded
strike pair to reduce mechanical self-information. Level imbalance is
(put OI-call OI)/(put OI+call OI). Change imbalance replaces OI with changes,
using sum of absolute changes as denominator. Level representation is averaged
over the window. Nonpositive denominators, incomplete pairs or stale/missing
OI mean unavailable. Recenter each measure by its *training-only* median and
use its sign for agreement/opposition, with the plain uncentered sign as control.

Match direction/time/volatility/price-context strata when testing incremental
information. Reuse the original frozen OI coding as another control, and show
whether different windows generate the same trades. Do not count each minute
in a repeated episode as an independent forecast. No side is asserted to be
'option sellers'; total OI cannot identify those parties or dealer gamma.

**Learning:** does OI contribute to future fee-inclusive payoff after conditioning
on price, rather than duplicate trend or reflect a move already completed?
SENSEX without valid OI is NOT_TESTABLE. Small old-data gains from a sparse new
sign choice cannot be promoted as significant predictive information.

## EN232 — Joint affordable contract and quantity selection

**Grid: initial cap {2,500;5,000} × ranking objective {nearest ATM;
lowest round-trip cost fraction; best response after cost} = 6.**

Use central EN227 episodes, no additions. Enumerate real eligible same-side
contracts before selecting size; size each using its own worst allowed buy
price, fee escrow and actual cash, never the parent's cached selected strike.
Respect the day cap. Evaluate nearest and cost fraction on one lot, then actual
funded integer quantity. Keep both one-lot and same-premium exposures in reporting.

For the response objective fit, at decision time, the preceding 20 contiguous
one-minute premium-close changes to an intercept plus signed X changes for
that contract. Require at least 15 nonzero valid X changes, finite prices,
full-rank design and a positive same-direction coefficient. This is a local
empirical response estimate, **not a measured Greek**. Project one frozen
noise-unit favorable X move over three minutes as 3*intercept+beta*sigma_X.
Subtract current round-trip spread/fees per unit and rank positive projected
net per full reserve; reject a nonpositive projection. Fit/noise are strictly
predecision. The proxy can be wrong under gamma, IV or asynchrony; report that.

**Controls:** original selected contract, same-time affordable random contract,
NO_TRADE, and a spend/quantity-matched alternative. Use real depth when present,
explicit proxy execution otherwise. **Learning:** does the exposure actually
purchased improve payoff, or is it just a risk increase/abstention/lot-rounding
effect? Never infer delta per rupee from a larger net total.

## EN233 — Forecast economic payoff rather than sign accuracy

**Grid: forecast horizon {3,6,12 minutes} × ridge penalty {1,10} = 6.**

Training candidates are causal first episodes of EN227 h=3/k=0.25 and EN228
one-close/one-noise extension, de-duplicated within five minutes per side. The
candidate generation and affordable original contract do not depend on labels.
Fit a standardized ridge conditional mean of the option's **fee-inclusive net
liquidation return per original full reserve**, and a 10th-percentile linear
quantile forecast with the same features and declared regularization. Record
the exact library/version and objective convention in the source freeze.

Labels use later executable entry and exit at the fixed horizon or earlier
native safety/hard-flat, never the best future sale. Admit only if predicted
mean - 0.25*max(0,-predicted q10) > 0. If both option sides qualify at the same
time choose the higher predicted score, deterministic strike tie-break; if
neither qualifies, cash. Do not choose thresholds after reading P&L.

**Controls:** unconditional payout mean, sign-only classifier on identical inputs,
ridge mean without downside penalty and fixed central setup. Include calibration,
error by payoff magnitude, cost coverage and abstention. **Learning:** is the
missing information economically predictive, or do these data only forecast
small moves unable to pay? If cash remains best, that is a substantive result,
not a reason to force an entry. A previous failed model is the benchmark, not a
reason to keep adding features to a tiny trade sample.

## EN234 — Causal incremental value of holding

**Grid: extra-hold horizon {1,3,6 minutes} × required safety margin
{0; one current sell-order fee} = 6.**

Use the same fixed entry episodes and training batches as EN233; also run P21
as a separate entry stratum. At each completed holding observation forecast
the incremental net value of holding versus selling **now**, including the
subsequent safety/hard-flat liquidation. Fit the same fixed eight-feature ridge
model (penalty 10), plus current net/R and age as two declared holding-state
features. One position/day gets equal total training weight regardless of hold
length. All candidate state outcomes must have matured before a training batch.

Stay only when predicted incremental value exceeds the declared fee-sized margin;
otherwise submit an exit for later fill. Sunk buy fees cancel in this comparison
but remain in full P&L; do not charge a fresh round trip at every hold decision.
Retain the native adverse-price safety and hard flat, cap total hold at 20 minutes,
and never cancel a queued safety exit to wait for model recovery. No additions.

**Controls:** parent's exit, fixed 3/6/12-minute exits and unconditional hold-value
mean; test without the March 2024 and June 2024 tails. **Learning:** can a
state-dependent policy reduce March-2-style giveback without the blanket floor
that sold June 2024's runner? Report tails lost as well as small losses saved.

## EN235 — Context-weighted additions without an all-or-nothing filter

**Grid: context memory {3,6 completed minutes} × sizing exponent
{0.5,1,2} = 6.**

Keep P21 original entries, exits and the 0.25R/0.5R gain-only arms. At an add
permission compute E=max(0,d*(X_t-X_(t-W)))/sum(abs(diff(X_(t-W:t)))) with
zero path giving zero; compute the equivalent futures E and take the smaller.
The add's premium/fees/escrow cap is min(2,500*E^exponent, remaining permitted
day commitment, free cash). Do not call E a confidence probability. Require full
history. Actual quantity must be an affordable whole lot; zero quantity is logged
as rounding/affordability, not an accurate 'bad trade' prediction.

This adjusts marginal exposure rather than tighten the original entry or core
stop. Its two stages still use immutable original-core R and cannot self-trigger.
No core trimming, no same-day risk refund, no replenishment from unrealized profit.

**Controls:** flat 2,500 adds, no adds, fixed smaller adds matched to total spent,
and training-stratified random context weights at the same add moments. Separate
all-year gain, 2026 reversal exposure and each lost major tail. **Learning:**
does recent path persistence carry sizing information, or does this simply buy
less and sacrifice the slow winners as previous confirmation rules did?

## EN236 — Conditional repricing with explicit quantity and latency

**Grid: initial-order lifetime {5,15,30 seconds} × quantity policy
{keep original quantity if affordable; resize at current executable limit} = 6.**

Packet evidence is required. Initial P21 order starts at its original 8% tolerance.
After the declared lifetime without a fill, recompute the original setup using
only received information and permit **one** replacement. Its limit is the lower
of current executable ask plus two valid ticks, original decision ask*1.25,
and the highest whole-tick price supported by remaining per-order/day cash and
fee reserve. If it cannot reach the current ask, do not buy. Original-quantity
policy cannot spend beyond its cap to preserve size; resizing may reduce size.

Cancel/acknowledge the old reservation before replacing it; a late old fill can
never coexist with a duplicate new full order. Preserve partial inventory,
submission count, old versus new price and decision timestamps. Fresh adverse
thesis cancels a buy; hard flat cancels all buys and prioritizes exits.

**Controls:** original fixed limit, universally wide limit, abandonment and
same-quantity capped marketable order. **Learning:** can conditional tolerance
avoid penalizing every trade's size merely to capture one fast runner, after real
latency, partials and missed fills? Minute bars cannot answer this seconds-level
question. Packet-only mechanical rehearsal need not wait for ten expiries, but
one session cannot establish profitability or true passive queue position.

## EN237 — Future-information test for sampled order flow

**Grid: sampled-flow accumulation {5,15,30 seconds} × future forecast
horizon {30,60 seconds} = 6.**

Use actual received full-depth snapshots on an eligible liquid future, joined
causally to index/options. Compute a sampled best-bid/ask price-and-quantity flow
imbalance, normalized by mean displayed depth over the accumulation window.
Compare with simple static queue imbalance and signed recent price change.
This is a **sampled proxy**, not a complete exchange order-event OFI stream:
hidden/intermediate updates and cancellations are not observed.

First separately regress same-window and strictly subsequent-window returns,
with the latter starting after the modeled decision/arrival latency. Training
uses earlier complete sessions only. Money arm buys only if its frozen linear
forecast exceeds current option cost according to the EN232 response model;
otherwise cash. Exit at the fixed horizon, later executable quote and full fees.
No signal from future/misordered/stale packets; reconnect resets all windows.

**Controls:** contemporaneous explanation, future price-only forecast, shifted
flow timestamps and matched random side. **Learning:** did prior flow tests lack
a lead, lack sufficient sampling, or lack enough payoff after costs? These are
different failures. SENSEX thin futures/absent packets are not automatically
replaced with NIFTY coefficients. This is conditionally testable, not currently
proven available on the historical cohort.

## EN238 — New opportunities without consuming the main book's ticket

**Grid: reserve one parent campaign slot until {14:00,14:30,14:55} × reserve
parent commitment {1,250;2,500} = 6.**

Create independent intent streams for unchanged P21 and fixed central EN227
(h=3/k=0.25, no additions for the new stream). Share a real chronological wallet,
inventory, quote capacity and day commitment. Until the declared reserve release,
the new stream may use at most one campaign slot and may not consume the parent's
reserved commitment. A parent order still has to be affordable and satisfy its
original conditions; reservation does not manufacture a fill.

At release, unused reservation becomes available prospectively. No retroactive
fills. Simultaneous intents prioritize parent, then timestamp, then deterministic
identifier. Pending orders consume slots; rejected orders keep submission counts.
Never close an open new trade merely because a future parent trade would win.
Maximum two funded campaigns and six buys apply across both streams.

**Controls:** parent only, new only, unreserved first-arrival combination,
and separate isolated wallets at equal total risk (labeled as different capital).
**Learning:** does incremental opportunity survive actual collisions, or repeat
EN09's mistake of using the slot before a major winner? Show missed-parent P&L
as an attribution, never as information available to the scheduler.

## EN239 — Persistent state router with explicit cash state

**Grid: ER_10 trend boundary {0.25,0.40,0.55} × hysteresis width
{0.05,0.10,0.15} = 9.**

Trend state requires ER above boundary+width and same-signed 10-minute X/F
moves. Rotation state requires ER below boundary-width and no central EN227
impulse; other observations are UNCERTAIN. A new state needs two contiguous
confirmations and must persist three minutes before another transition. Missing
input immediately blocks entries and resets confirmation; exits remain active.

Route central EN227 continuation episodes in TREND, central EN230 reversal-size2/
midpoint episodes in ROTATION, and buy nothing in UNCERTAIN. Routing affects
new entries only; never abruptly change an open trade's stop on a state label.
Both specialists retain their fixed lifecycle. Do not force a trade for each
state; economic contract/cost checks can still abstain.

**Controls:** each specialist alone, their unfiltered union under the same shared
capital, fixed 50/50 reserved-budget mixture, and router without hysteresis.
**Learning:** does adaptive context improve **conditional payoff**, or merely
select cash/lose scarce winners like the earlier state models? Attribute gain
to setup specialization versus fewer trades and less risk. These state labels
are observables, not claims to know a dealer's gamma or tomorrow's regime.

## EN240 — Fixed, auditable successor construction

**Grid: contract policy {original; EN232 response ranking at cap2,500} ×
add policy {P21 flat gain-only; EN235 W3/exponent1} ×
exit policy {entry-only fixed template; EN234 horizon3/margin0} = 8.**

All eight use **central EN227 h3/k0.25 entries**, generated before contract
selection. The original-contract arm uses the same picker/cap as EN227. New
contract selection and learned exit require their declared causal inputs and
training warmup; missing model coverage cannot be replaced with hindsight.
There is no search for whichever entry or model won the other families.

The adaptive holding forecast uses the **immutable original core** features,
net/R and clock as in its no-add training, not a new aggregate-add feature
distribution. Its exit instruction closes the whole campaign, and actual
additional sell fees remain in the ledger. This is a core-led policy, not a
claim that the fitted model predicts the aggregate marginal value of all adds.

These central choices are specified now. Keep all one-component-OFF combinations,
plus NO_ADD, native E03.2, P21 and EN227-only controls. Run independent and truly
shared continuous accounts, with all the original accounting, limits, sweep,
submission/campaign and hard-flat rules. EN235 caps additions, never the core.
When the fixed-template exit decides to sell, no add can override that exit.

**Learning:** do cost-aware contract selection, contextual additions and adaptive
holding independently contribute on the same new admissions? If a combined cell
looks good but one component adds no value, report the simpler mechanism. Do not
nominate a combination because it merely inherits one giant historical winner.
At most two distinct mechanisms can leave this research as prospective hypotheses;
none is a production successor until the separate fresh-evidence test passes.

## Suggested execution order and deliverables

1. Audit the dated metadata/clock limits and raw admission funnel; implement EN226
   and the fixed entry-only controls. Census activity before any new money.
2. Run EN227–EN230 as standalone entry studies. Identify whether signals add new
   economic opportunities rather than only inflate turnover.
3. Run EN231/232/233 on the same causal episode universe; show incremental
   information and payoff calibration, including cash choices and affordability.
4. Run EN234/235 with fixed entries and money attribution. Neither may be praised
   for turning hindsight peaks into automatic fills.
5. Implement EN236/237's mechanical packet engine only where actual inputs exist;
   else publish their unavailable/data-contract findings. No invented data.
6. Run the already specified EN238–EN240 interactions; do not insert old-data
   best settings from earlier steps. Their outcomes remain development evidence.

For every family save RULES, effective settings, activation/coverage/affordability,
complete trials, fee/fill ledgers, source/data hashes, independent reconstruction,
restart/no-lookahead checks, robust/missing/null results, and ANATOMY22 component
tables: where it gained, where it lost, which tails were removed, recent failure,
what is new versus prior families, and the specific question answered. The final
LESSONS report must distinguish statistically unsupported, economically losing,
execution unavailable, capital trade-off, alias and useful developmental lead.

This design is based on the local review plus primary sources cited in
`REVIEW22.md`. Published mechanisms motivate tests; none supplies a guaranteed
profitable NIFTY/SENSEX expiry parameter set. New provider acquisition, recorder
export or prospective deployment must follow its authorized workflow separately.
