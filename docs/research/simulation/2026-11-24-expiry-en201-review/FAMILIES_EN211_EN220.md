# Proposed EN211 to EN220 research families

Ten families, 69 finite proposed configurations plus named controls. This is
a design, not implemented/scored strategy code. Every historical session
remains exposed. No result or promotion is claimed for these proposals.

The audit in [REVIEW21.md](REVIEW21.md) supports two development leads:
earlier gain-only additions and ATM additions. It also shows that the combined
initial/add delay, economic affordability and parent-exit routing need to be
understood before more threshold tuning. These designs address those causes.

## Common contracts and benchmark design

- Initial wallet 30,000; shared day commitment at most 10,000 including filled
  premium, fees, pending reservations and exit-fee escrow. Retain the one-third
  spendable-cash bound and 50% new-high profit sweep unless a family explicitly
  varies the controller. No margin, short options, borrowing, top-ups or
  unrealized-profit risk credit. Spent premium commitment is never recycled.
- Reuse corrected18/20 accounting and pure strategy functions through a
  versioned adapter. All new functions OFF must reproduce archived controls.
  Do not edit those immutable studies. Risk, stage and clock state survive
  restarts and partial fills. Protection remains an intention, not a guaranteed
  stop price. Entry halts never disable exits.
- Published benchmark triangle: native E03.2, EN187:0012 and EN202:0001,
  using explicitly matched cash/cost/execution contracts, plus no-add controls.
  Keep original-capital historical references separately. A strategy change
  to a research parent is not automatically an operational E03.2 successor.
- Score NIFTY and SENSEX separately, and EARLY/LATE sleeves descriptively.
  Do not choose an index/year-specific winner after reading results. Shared
  capital requires an actual common chronological account, not summing books.
- All bar decisions use completed information and later executable opens.
  Quote studies use actual received packets, causal timestamp joins, fresh
  contra-side depth, shared consumption and whole lots. Paper estimates are
  not real exchange fills. No reconstructed subsecond path from minute OHLC.

## EN211 Causal quote execution and signal expiry

**Grid: modeled send/fill latency {0,5,15,30 seconds} × admission state
{original complete signal, freshly revalidated signal} = 8.**

Hold the strategy/size fixed at the early gain-only book. Route initial and
add orders separately so their delays can also be measured independently.
Execution must use the first eligible recorded quote strictly after order
arrival, including in the zero-added-latency control. Quantity, freshness,
fees and chase limits still bind. Revalidation recomputes the original
setup as of send time; it does not weaken its conditions or use a later
packet. Hard safety invalidation always cancels a pending buy.

Preserve exchange timestamp, local receipt, completed-feature time, decision,
intent and modeled fill clocks. Missing receipt timestamps or depth make
that fidelity unavailable; clock uncertainties must not become zero delay.
The existing one-minute initial-only/add-only/joint diagnostic is a separate
bar stress, not data for these second-level fills.

**Controls:** original next-open bar model on aligned dates; frozen signal
without revalidation; separate initial/add delay arms. Compare like input
sources, not packet-derived bars against another vendor without reconciliation.
**Learning:** how much fragility is price movement, stale signal, lost fill,
changed quantity or manager timing. This is the first prerequisite, not an
assertion that faster trading guarantees money. Needs real recorded packets;
minute-only history cannot score it.

## EN212 Earlier permission crossed with the added contract

**Grid: first core-net arm {0.125,0.25,0.5}R × added contract {SAME,ATM} = 6.**

Use gain alone, initial cap2,500, add cap2,500 and at most two added tranches.
The second stage requires twice the first arm on immutable original-core R.
All original quote/risk/time/safety constraints remain. An ATM contract must
actually exist and be affordable. No new position because an old unfilled
signal later became a winner.

**Controls:** no adds, original0.5R/breakout lead, same arm/same contract,
same arm/ATM, and one-minute initial-only/add-only/joint delays.
**Learning:** whether the two independently observed leads cooperate, or
whether early ATM buying increases the 2026 reversal loss. Report marginal
tranche money, not only the larger combined total. The0.25R/SAME cell is an
explicit previously seen reference, not a newly discovered strategy.

## EN213 Revalidated initial entries after a missed fill

**Grid: rescue window {1,2 completed minutes} × fresh chase cap {4,8,12%} = 6.**

Change only the initial entry. If its first order is not filled, allow at
most one rescue submission within the window. Recompute the parent setup
using information available at that new decision, price at the fresh ask,
and submit for a later executable observation. The rescue must not use the
old ideal price, retroactively enter at the missed timestamp or restore an
invalidated signal. Missing/failed confirmation ends the attempt. It consumes
the existing six-child-submission limit, not an expanded retry budget.

The limit is based on the new causal ask, but the risk allocation cannot
exceed the original initial allowance. Explicitly record the price paid
above the first limit. Cash/R and holding clock begin at actual fill; original
setup metadata is retained separately. The hard exit is unchanged.

**Controls:** abandon after the original rejection; keep the original limit;
ordinary immediate-entry baseline, all under matched delays.
**Learning:** the initial-only delay removes nine funded NIFTY campaigns.
Can a bounded, still-valid rescue recover value after paying the later price,
or does it simply buy deteriorating opportunities? This is not another retry
rule on additions, which barely rejected in the last round.

## EN214 Add protection tied to a broken price thesis

**Grid: tranche-net loss {10,25% of its own reserve} × invalidation
{FUTURES,JOINT_INDEX_FUTURES} × consecutive reads {1,2} = 8.**

Use the fixed early gain-only parent and same-contract adds. A premium loss
alone cannot trigger this sale. Also require the signed futures move from
the add's decision level to be adverse by at least one pre-add noise unit.
JOINT requires an adverse index move of its own corresponding unit as well.
Noise is the RMS of the preceding20 complete one-minute changes, frozen at
the add decision; no full-day scaling or future observations. Missing history
cannot manufacture invalidation. Reset counts on missing/nonconsecutive reads.

Sell only the affected add. A core safety/flat exit overrides it and exits
everything. A stopped tranche cannot be re-bought, used premium never returns
to the risk allowance, and a sale's fees are charged once.

**Controls:** no add-specific exit; premium-only stop at the same threshold;
whole-campaign exit at the same joint trigger.
**Learning:** separate ordinary premium noise (all four prior trimmed adds
recovered) from observable failure of the underlying move. Count retained
winners and genuinely avoided losses separately. No claim these thresholds
are already effective.

## EN215 Continuation permission before the banker exits

**Grid: original-campaign net arm {0.25,0.5}R × bank fraction {one third,
one half} × continuation-confirmation reads {1,2} = 8.**

Apply only to the causally routed EARLY sleeve; LATE retains the original
lease. No additions in this family. At the gain arm, assess the fixed
three-minute JOINT price/cash-progress proof. If continuation is confirmed,
sell the rounded-up banking fraction, leaving at least one whole lot, then
manage the remainder with the unchanged central3/8 lease. Otherwise bank all.
With one lot, bank all and mark the partial mechanism unavailable.

Continuation starts only after the actual partial fill. Risk/R and entry
clock never reset; native safety and hard flat remain. A remaining net floor
is an exit instruction, never finance for another purchase. Do not wait for
1R after the original target has already sold everything.

**Controls:** unchanged banker; bank all at the identical arm; keep all with
the same proof/clock. **Learning:** whether an early, affordable split gives
the banker access to tails without converting every winner into a long hold.
Preflight must demonstrate actual partial fills/continuations; arming alone
does not establish support.

## EN216 Additional lots with their own economic holding horizon

**Grid: maximum extra holding after the core banks {3,6 minutes} × renewal
proof {NET_PROGRESS,JOINT_PROGRESS} = 4.**

Use early gain-only same-contract additions. The original core banks on its
unchanged TARGET/TIME rule. An additional tranche may remain only if its own
fee-inclusive liquidation net is positive and has progressed over the last
three completed observations. JOINT also needs the original three-minute
index/futures directional progress. No sufficient own history means no renewal.

Each retained tranche is managed from its own actual entry history/reserve;
it does not inherit a fictional open core, a reset R or the core's sold lots.
Stop it on failed proof, its native loss protection or the new fixed deadline,
whichever is first. Core hard safety/flat exits still close all components.
Never extend the original absolute hard exit. No new purchase follows banking.

**Controls:** all tranches exit with core; unconditional same extra holding;
core bank without additions. **Learning:** are added lots sold too soon
because they inherit the older core's clock, and can a short paid continuation
earn its fees without a blanket longer hold? Requires explicit residual-lot
and restart tests; a closed anchor must not suppress exits.

## EN217 Test what the addition threshold should measure

**Nine configurations, not a Cartesian mix of incomparable units:**

- Original core-net/R arms {0.125,0.25,0.5}.
- Original premium-return arms {15,30,45%}.
- Signed futures movement since core fill {0.5,1,1.5} pre-entry noise units.

All require the actual original-core fee-inclusive liquidation net to be
positive, fresh quotes, and the same2,500 add cap. The second stage needs
twice its first-stage threshold. Futures noise uses preceding20 completed
changes known at core admission, not the session's eventual volatility.
Record the exact point where each unit grants permission and the actual
quantity requested. Net/R includes fees/escrow; premium return does not.

**Controls:** original0.25R gain-only, matched no-add and delayed-add arms.
**Learning:** whether R-based permission unintentionally changes with lot
rounding/fixed fees, versus a price/noise-based rule that retains a common
cash-profit requirement. This allocates risk; it does not turn movement
strength into an uncalibrated winning probability.

## EN218 Capital protection that accounts for banked profits

**Grid: protected starting trading cash {24,000,26,000} × ratchet fraction
of retained-wallet gains {0,25,50%} = 6.**

Explicit research controller alternative; do not silently change live brakes.
Let C be spendable cash after the previous day's50% sweep; let Cpeak be its
historical high at those same boundaries. Maintain nondecreasing protected
floor F=max(previous F, starting floor + fraction*max(0,Cpeak−30,000)).
Set D=min(10,000,C/3,max(0,C−F)), floored in paise, before the day starts.
All buys/fees share D. The vault is excluded from C and cannot be pledged.
Use the fixed early gain-only parent with no other new management.

**Controls:** legacy controller; headroom controllers with matched starting
loss allowance; fixed protected-cash floor. All sweeps identical.
**Learning:** distinguish loss of deposited cash, giveback of retained gains
and already-banked wealth, without resets or top-ups. Publish total wealth,
spendable cash, vault, budget-zero halts AND whole-lot affordability blockage.
No guaranteed real-broker floor is claimed from the normalized fee model.

## EN219 Quote-event entries with completed market context

**Grid: evaluation cadence {5,10,30 seconds} × context definition
{COMPLETED_MINUTE_CONTEXT,PACKET_ROLLING_CONTEXT} = 6.**

This is a new causal admission adapter, not early access to a finished candle.
COMPLETED_MINUTE_CONTEXT uses the last complete10-minute feature context and
new actual index/futures quotes for the original breakout/pullback crossing.
PACKET_ROLLING_CONTEXT recomputes the same declared lookback features from
the trailing packet-derived window ending now. All strategy thresholds,
initial allowance and safety limits stay fixed. Cap campaign/submission counts
as before. Always execute later than the decision with the measured/modelled
latency, not at its trigger price.

Use recorded packets, native timestamps and a declared clock origin; never
interpolate minute OHLC into second bars. Packet-derived features are not
asserted to equal all exchange trades. Replay the matched one-minute control
from that same packet source and publish feature/coverage differences before
comparing money. Missing needed history/contracts means UNAVAILABLE.

**Controls:** original minute strategy on aligned input; scheduled versus
packet-arrival trigger at identical latency; fixed price/size/fee assumptions.
**Learning:** does earlier causal recognition improve admissions, or merely
create more false starts and costs? Speed itself is not the hypothesis.
This family requires adequate packet evidence; the197 minute sessions alone
cannot support it.

## EN220 Fixed interaction test of the active leads

**Grid: gain-only arm {0.25,0.5}R × added contract {SAME,ATM} × controller
{LEGACY,EN218 central protected24,000/25% ratchet} = 8.**

All central settings are specified now, not chosen from the best outcomes
of other families. No tranche stops, floors or retries are included because
the previous central choices were inactive. Same original entries and
cash/risk accounting, with native E03.2 and the two research parents published
as separate matched benchmark tracks.

**Controls:** every single-component-off counterpart; no adds under each
controller; initial-only/add-only/joint latency stresses. Decompose initial
core money, additional-tranche money and chronological capital-path effects.
**Learning:** is there a supported interaction, or is all extra profit simply
more exposure or a more tolerant controller? Do not pool two component
improvements found separately and assume their combination works.

## Execution order and evidence gates

1. Audit clocks and current coverage first (211). Distinct minute-delay
   diagnostics remain separately available. No provider/export is authorized
   by this proposal; data acquisition has its own existing workflow.
2. Before financial review, count causal opportunities, affordable lots,
   genuinely changed funded paths, EARLY/LATE routing, event precedence,
   missing inputs and duplicates on BOTH indices. A threshold that loses to
   an earlier exit is a design issue to resolve before a source freeze.
3. Complete meaningful positive/negative fixtures for each new action,
   actual-tape prefix causality, outstanding-order restarts, split fees and
   missing quote cases. Freeze source, data, registry, criteria and controls
   in Git before financial scoring. Any count-only design revision must be
   separately versioned, justified and archived before seeing its money.
4. Do not spend a full financial grid on aliases or NOT_IDENTIFIED mechanisms.
   Preserve the census/reference receipt and the reason. No money-based
   replacement thresholds or silent changes after the freeze.
5. Score every supported registered cell once. Publish ordinary/adverse/
   catastrophe assumptions, continuous wallets, independent sessions,
   initial-only/add-only/joint delays and partial-capacity stress separately.
6. Retain the prior round's verdicts. For this new study, register strategy
   improvement and capital-frontier evidence as distinct outcomes. Compare
   management/entry changes under the SAME controller before crediting alpha.
   UPFRONT remains a published capital contrast, not the only definition of
   success. Include actual worst committed premium and marked drawdown.
7. Require sufficient distinct changed sessions/years for mechanism claims;
   arming or adding a label is not a changed trade. Management support target
   remains10 changed states on10 sessions/two years for development screening;
   allocation changes20 campaigns/two years. One packet expiry cannot qualify.
   Freeze monetary gates before scoring: latest40, joint-delay and bad-fill
   sensitivity, profit and paired improvement without the best two days,
   marked DD, economic inactivity and adjacent-parameter stability.
8. At most two unique hypotheses may advance to a separately registered new-
   evidence study. No old-data pass is live qualification. Fresh data/forward
   periods and support requirements must be stated before opening them.

## Research sources and limits

[Kite streaming fields](https://kite.trade/docs/connect/v3/websocket/) support
the event-clock/data collection requirements in211/219, not actual fill proof.
[Risk-constrained Kelly research](https://web.stanford.edu/~boyd/papers/kelly.html)
motivates comparing growth with explicit drawdown constraints; no Kelly
fraction or calibrated probability is estimated from37 selected campaigns.
[Cost-aware dynamic trading](https://www.nber.org/papers/w15205) motivates
accounting for friction and the timing of exposure adjustments, not a claim
that its model proves an Indian expiry edge.
[Backtest-overfitting research](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf)
supports preserving the complete search history and treating these repeatedly
examined sessions as development data. These are structural research choices,
not literature-backed promises of a profit multiplier.
