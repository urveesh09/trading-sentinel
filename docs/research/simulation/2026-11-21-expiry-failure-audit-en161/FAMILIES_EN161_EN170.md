# EN161–EN170 — ten bounded families after the failure audit

PROPOSED ONLY.80 nominal variations, not scored or selected. These are research
questions, not ten promised winning strategies. No change to historical gates,
Production, E03.2/EN55 registrations, capital, fees or loss brakes. A family
contains multiple variations plus controls; it is not one arbitrary parameter
try, nor permission for unlimited tuning until a result looks attractive.

## Required work before another strategy score — outside the slots

1. Integrate the versioned prefix14 cache fix in the next research engine,
   preserving round13. Repeat sequential discarded-prefix tests and compare
   all prior completed-bar signals. Audit other id-only caches used with copies.
2. Implement an independent event-ledger verifier: absolute cash, inventory,
   timestamps, reservations, costs, limits and zero short inventory. Do not
   equate calling the same replay twice with independent execution validation.
   Forced call/put10x paths must pay correctly; banker controls must exit early.
3. Separate price-observation time, bar completion, submission, arrival and
   fill. Minute entries use first eligible subsequent OPEN proxy, not that
   bar's CLOSE. Its eventual volume is a bar proxy; all reports must say so.
   Fine-speed claims require qualified synchronized source/depth; none of the
   ten below requires inventing second-level history.
4. Preflight mechanism activity and whole-lot geometry BEFORE P&L. Collapse
   equivalent cells; retain aliases. If banking cannot leave a funded whole
   lot, report the fallback instead of pretending to sell half a single lot.
5. Preserve all studied dates, missingness, calendars and chain exclusions.
   No new downloads under this plan. Current archive is development only.

## Common book and comparison definitions

Start30000 own cash. Original cumulative profit sweep50%, non-resetting loss
brakes and4000 hard halt stay. No margin/topups/borrowing or opening shorts.
Maximum daily **full-premium+worst reserved order-fees** loss budget2500, at most
3 aggregate open lots,2 opening submissions/parents per session. A replacement
buy consumes that same submission budget. Only sell inventory actually owned.
One active parent unless the explicitly declared combined component contains
two legs; its total lot/cash/reserve cap remains the same. Never reinvest a
profit into risk above the original daily cap. Stale/missing bid means retry
or unresolved loss reserve, not a fabricated stop fill. Hard close follows
the dated source/session contract, never later than its actual permitted close.
For this pre-auction minute study use flat15:14 and no new entries after15:00.

**N** is native E03.2's exact price/futures entry evaluator and native exit
ladder, with explicit normalization: put_mult=call_mult=1,max_lots=3,
day_budget2500,2 buy submissions/parents, inherited native nominal parent room
and full-premium risk reserve. Bind EVERY effective field/source hash in the
next freeze; no inference from labels. Window13:00–15:00. Normalize the
reference and candidate identically. Separately retain literal native E03.2
and EN55 as external references, labelled when sizes/cost budgets differ.
S/T remain the literal round13 bankers and must reproduce their archived
results. Do not silently replace missing SENSEX OI with price signals.

Use the same observations/fills/fees for each candidate and own comparator.
Matched random controls retain candidate event times, number, direction count,
holding/risk opportunity mask and lot geometry. Randomize at expiry/session
level, not thousands of dependent bars treated as independent trades. Freeze
one shared set of random seeds; report all results, not the luckiest seed.

Three **separate** evaluation tracks replace the one impossible universal test:

- **ENTRY/EXIT:** paired same-funding after-fee net, losing-parent net, max/95%
  loss, drawdown, win payoff and actual3x/5x cashouts; ordinary/adverse fills,
  delayed-order stress, all years and recent40. Report best1/2 removal; a tail
  mandate may rely on tails, but that dependence must not be hidden.
- **RISK:** lower tail loss/drawdown/halt frequency with unchanged hard caps,
  plus opportunity cost/retained profits. No demand for positive reset-day
  alpha when the policy intentionally acts only after prior losses. Require
  at least90% of positive base net in both ordinary/adverse continuous paths
  and lower marked drawdown to call it a risk screen success; otherwise FAIL.
- **COMBINATION:** joint ledger/shared money beats its literal component
  controls; singles are evaluated as singles, never required to beat themselves.

These are NEW development-screen criteria, not revised historical passes. Any
claim of market qualification needs an unchanged rule on new expiries, normal
and adverse economics and measured activity. Register no more than2 unique
economic candidates across the round. Fewer than20 distinct changed funded
parents (or fewer than10 relevant loss/runner states for a management question)
means INCONCLUSIVE for an edge claim. Descriptive case studies remain useful.
For a prospective tail policy, report tail frequency/payoff intervals and all
losses;20 sessions are not20 tickets. No significance claims from this grid
without a predeclared multiplicity- and expiry-dependence-aware analysis.

## EN161 — funded long-horizon continuation

**Why:** banker exits around2x while many same-contract3x marks arrive24–60
minutes later. EN138 tested funding geometry; this extends the terminal
horizon substantially, keeping actual cash recovery explicit.

**8 cells:** target cashout multiple{2,2.5} ×required recovered fraction of
initial premium+buy fee{.75,1} ×maximum age from initial fill{40,60}minutes.
Entry/contract=N. At trigger, choose the smallest whole-lot sale whose modeled
net proceeds reach the registered recovery fraction. Continue only AFTER the
sale fills. If fewer than1 whole lot would remain, bank all; no fractional lots.
Freeze remaining inventory, actual recovered cash and remaining max premium
loss. Runner keeps the native floor/trail and hard close; change only its age
cap. Native hard/structural stops still apply. Do not reset the age at banking.

**Controls:** original N; bank-all same trigger; same initial size with a fixed
40/60-minute hold; original funded-runner implementation. Record count of
fundable runners, actual retained exposure, filled profit recovery and remainder
payoff separately. Fail if improvement is just larger initial size or recovery
is assumed before fills. Screen ENTRY/EXIT, with separate tail reliability.

## EN162 — protect the late opportunity's ticket and budget

**Why:** late native hero is absent from S/T and continuous-wallet losses can
block it. EN09 showed an early setup stealing the later winner's admission.
This tests reserved capacity, not a prediction that late trades generally win.

**6 cells:** early budget{1000,1500,2000} of2500 ×late confirmation{NATIVE,
PAYOFF_AGREES}. Early entries13:00–14:30; late14:30–15:00. The rest of2500 is
reserved for one late parent and one buy submission. Early uses S on NIFTY;
OI-unavailable SENSEX is UNAVAILABLE for this family. Late uses N, at most one
lot, no put double. PAYOFF_AGREES additionally requires selected option bid
and signed future CLOSE both above their values2 completed minutes earlier;
do not let the confirmation change the strike after inspecting future results.
Unused early budget does not enlarge the late risk. One open parent at a time;
if early exposure still exists, late is missed, not forced closed for a hindsight
winner. Whole-book halt overrides both sleeves forever; no weekly reset.

**Controls:** equal allocation with native shared submissions; both sleeves
without reserved admission; late alone at its identical risk; pure early S.
Identify lost early winners, admitted late losers/winners, blocked-by-open and
blocked-by-halt separately. ENTRY/EXIT plus shared-wallet verification.

## EN163 — one-lot net-profit floor with a longer upside mandate

**Why:** the single-lot constraint makes fractional banking impossible. Prior
EN127 trailed a runner over a short horizon; here the entire single-lot ticket
gets a state-dependent cash floor and an explicitly longer horizon.

**8 cells:** arm at peak net liquidation{.5,1}×initial reserve ×absolute net
floor{0,.25}×reserve ×max age{24,40}minutes. Entry=N, one lot. Until arm, use
native stop/structure. At arming, disable the fixed2x bank/time exit and replace
with the registered age/floor; keep hard close. After arm, first completed bid
whose net liquidation is below the absolute floor schedules an exit, not a
guaranteed fill at the floor. Floor never moves down; premium reserve does not
increase. Actual sell can lose after a gap. No partial/fictitious liquidation.

**Controls:** one-lot N; fixed long hold without floor; static premium trail;
prior net-peak runner. Show profitable peak→negative exit frequency and tail
capture cost. Native exits that preempt a condition must be logged. ENTRY/EXIT.

## EN164 — size against the entry's actual invalidation geometry

**Why:** loss caps work but many wrong trades still lose several hundred.
EN21 halves all positions; this asks whether only expensive-to-invalidate
setups should get less size. This is a RISK study, not claimed entry alpha.

**8 cells:** planned loss budget{225,450} ×residual quantile{.75,.90}
×underlying-barrier padding{0,.25}entry ATR. Entry/contract=N. At the decision,
use its native signed underlying invalidation distance plus padding. Fit the
existing prior20-change signed option/future response, with strictly prior
residual quantile. Conservative option loss estimate is the larger of native
35% premium and signed-delta×invalidation-distance+residual allowance.
Add buy/sell fees and size DOWN in whole lots to planned loss budget, never
above native lots or full-premium reserve. Missing fit =>one lot only if it
fits BOTH contracts, otherwise no entry. A modeled stop loss is never the
catastrophic reserve. No changes to exit triggers in this family.

**Controls:** N; fixed one lot; static fractions matching risk expenditure;
constant native stop-risk sizing. Report gap losses beyond plan and full loss
within reserve. RISK track; never apply an impossible reset-day-alpha gate.

## EN165 — common-volatility-adjusted option breadth entries

**Why:** the earlier option-implied/OI direction had some information but
insufficient economic payoff. Existing flow filters mostly followed E03 price.
This tests a causal ENTRY from coherent relative repricing without requiring
the late E03 impulse first; aggregate OI is not called seller positioning.

**8 cells:** lookback{5,10}minutes ×pairs{3,5} ×agreement fraction{.6,.8}.
At12:45 freeze nearest ATM symmetric paired strikes using current index only.
For each available same-strike pair, compute CE change minus PE change over
the window, divided by entry-time pair premium (positive finite). Count signed
pair votes exceeding their own roundtrip per-share friction hurdle; require
registered agreement. Direction=sign of median pair difference. A rising
common straddle alone cannot create directional votes. Require future change
over that same window to agree. Trigger on first crossing from no agreement
to agreement; rearm only after agreement disappears for2 completed bars.
Use N's affordable selector, one lot, target2x,12-minute hold, native35% stop.
Max2 submissions;13:00–14:30 so comparison with S is honest. Missing required
pairs =>no decision with reason; do not shrink basket opportunistically.

**Controls:** same clocks futures direction; same clocks random side; unadjusted
option-return breadth; same new entries with N's exits. Compare matched actual
net, not just56% direction accuracy. ENTRY track; export activation counts.

## EN166 — fixed-strike approach/crossing with coherent premium response

**Why:** affordable far options only become convex payoffs if the underlying
travels toward/through the strike. EN19 waited for a late pinned-range break;
this tests actual strike migration rather than assuming pinning/dealer gamma.

**8 cells:** signed approach distance{0,.5}×prior30-minute future noise
×premium agreement{1,2}completed bars ×hold{12,24}minutes. At13:00 freeze ATM
and the next2 OTM strikes per side. Starting outside the approach band, require
index and basis-adjusted future to enter it in the same direction. Basis is
the median future−index over the preceding10 bars, fixed before evaluation.
For distance0 require the index crosses the strike. Candidate's actual bid
must rise for the registered count, then buy that fixed strike only if one
lot reserve fits1250. No replacement by a cheaper strike. At most one trigger
per fixed strike;2 funded attempts/day. Native stop/structure and15:14 close;
sell-all at2x or hold cap. Entry13:00–15:00, no OI dependence.

**Controls:** same crossing without premium condition; N at matched times;
random side/strike among equally affordable candidates. Require sufficient
activations before P&L; if crossings are already too expensive, that is a
feasibility result rather than a reason to expand capital. ENTRY track.

## EN167 — joint stop/payoff/horizon frontier at constant risk

**Why:** faster/no stops have been challenged, but the desired longer payoff
must be compared jointly with affordable stop-risk size. Repeating stop-only
optimization while keeping an incompatible target cannot settle that question.

**12 cells:** premium stop{20%,35%,50%} ×cashout target{2x,3x}
×hold{12,40}minutes. Entry=N. Fix planned stop loss450 including order fees;
size DOWN by each cell's stop distance, max3 lots and original parent/daily
full-premium cap. All stops remain completed-minute decisions with subsequent
fill, hard close/native structural invalidation retained. No latency variation
or new entry filter is mixed in. No expanding the budget for wider stops.

**Controls:** N at same planned-risk sizing; equal-one-lot12-cell grid; original
native size. Report both frontiers: a size advantage must not be called an exit
edge. Screen ENTRY/EXIT and RISK separately. Prefer stable neighboring regions
only as development descriptions, never choose one cell from the best year.

## EN168 — choose bank versus a genuinely longer continuation

**Why:** EN141 one-more-minute actions and EN118 mostly-cash models used a
short payoff horizon. This tests actual24–60-minute alternative liquidation
paths on an existing owned position, including sunk entry cost correctly.

**6 cells:** ridge penalty{10,100} ×continuation cap{24,40,60}minutes.
Entry=N, one lot. At minute8 or first+100% premium, choose BANK or CONTINUE
once; continue follows native hard/structure/trail but no fixed2x bank, with
registered horizon and hard close. No repeated minute-by-minute switching.
Fit paired after-fee continuation-minus-bank outcomes from earlier complete
expiries only. Features fixed: signed future progress/entry ATR, elapsed time,
current net/reserve, peak giveback/reserve, prior option-response residual.
Standardize using prior training data only; ridge with intercept, no feature
search. Train on at least30 distinct funded entry days and100 states; otherwise
UNTRAINABLE/cash action with no invented forecast. Embargo overlapping parent
outcomes and group validation by expiry. Accept continuation only if the prior
expiry-block90% lower bound on incremental value is positive. Any calibrating
resample draws whole dates, never independent rows. Infinite/unstable =>BANK.

**Controls:** bank always; continue always each horizon; same features with
permuted expiry labels; prior one-minute model. Show whether it actually differs
from a fixed rule. EXIT track, statistical limits prominent. No in-sample pass.

## EN169 — bank one lot, buy a separately capped tail replacement

**Why:** a one-lot book cannot keep half. EN65/133 added fresh bets after
banking and lost; do not rerun identical bets. This tests a specifically
cheaper different-strike replacement, with actual banking and all extra costs.

**8 cells:** replacement reserve ceiling{250,500} ×OTM offset{1,2}strikes
from the SOLD contract ×replacement hold cap{24,40}minutes. Entry=N one lot.
Bank at2x. Only after confirmed full sell, if original index/future direction
still agrees over2 bars, submit one same-direction replacement at the declared
farther strike. Buy reserve≤minimum(cell ceiling,50% of actually realized net,
remaining original daily risk/cash). No remaining buy submission =>no replacement.
No fresh banked-profit money above the original daily2500 cap. Missing/too dear
strike =>skip. Replacement uses35% stop and3x target, hard close, no retry.

**Controls:** bank/no replacement; keep original lot; previous EN65/133; a new
bet at original strike under identical replacement reserve. Preflight economic
identity: aliases of earlier families do not count as new evidence. Break out
core P&L, replacement P&L, fees, missed fills and downside separately. ENTRY/EXIT
plus portfolio cash-flow tests. Lowest priority if current lot affordability
makes it inert or equivalent to the earlier failed implementation.

## EN170 — fixed factorial component interaction, not a tuned controller

**Why:** prior combinations were sparse or merely renamed single components.
Test whether new entry timing, planned loss size and long funded payoff are
complementary, using all8 masks and a shared ledger.

**8 masks:** ENTRY breadth from EN165 fixed(W5,pairs5,fraction.8);
RISK from EN164 fixed(loss450,q.9,padding0);TAIL from EN161 fixed(trigger2.5x,
recovery1,maxage40). Mask000 is N; entry mask changes N's signal but keeps
window13:00–14:30 for EVERY mask, so comparisons do not confound entry hours.
The main111 must beat000 and each single component net under identical money,
and improve drawdown or retained tail payoff without larger maximum reserve.
Report pair interactions as differences of differences, actual common changed
days and inventory, not independent p-values. Single masks are descriptive
controls; do not require a single to strictly outperform itself.

No outcome-selected component substitution after scoring. A failed/inert
component remains visible and may make the combination INCONCLUSIVE. Current
history is development only; no forward nomination merely because111 ranks
first among80 exposed cells. COMBINATION track.

## Implementation deliverables / priority

Implement source-safe engine and pure policies in a NEW versioned folder.
Priority161/163/167 addresses payoff mismatch;162/164 addresses lost access and
loss magnitude;165/166 tests earlier entry information;168/169/170 depends on
training/affordability/component feasibility. Do not spend an unsupported slot
quietly tuning another strategy. Grid is family-grid.json,80 nominal cells.

Freeze source/input/money/session/criteria and all family bindings BEFORE any
new financial score. Retain original N/S/T/native references and all failures.
Report ANATOMY/COMPONENTS including funded3x/5x sales, their frequency, premium
and whole-wallet returns, and cash-at-risk BEFORE/AFTER banking. Profit floors
are exit intents subject to gaps. Keep recent40/year/source/lot stress tables.
Choose at most2 prospectively registered unique economic candidates only with
honest support. Reproduce controls and independently audit cash. Tests proving
a13x forced path cannot establish that the signal predicts it.
