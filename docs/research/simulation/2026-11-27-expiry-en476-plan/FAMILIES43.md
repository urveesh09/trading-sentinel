# Ten bounded work families: EN476–EN485

These are ten work packages, not ten independent new alphas. Four primary
contrasts per family at most; exact old controls and numerical fixtures are
not additional nominees. Implement only a supported question. Three information
families explicitly continue previously blocked work; do not count their new
numbers as discovery. The retired aggregate-candle feature branch stays closed.

Shared financial/clock/selection rules are in [PROTOCOL43](PROTOCOL43.md).
The developer must freeze executable contracts before new scoring. This prose
is a proposal, not a completed executable freeze or profitable backtest.

## EN476 — What could the real wallet actually buy?

**Type:** economic validity, not alpha. **Priority:** first.

**Hypothesis.** Normalized lots/fees materially change affordability and hence
the supposed opportunity set. We must know the direction and magnitude before
asking another model to select contracts.

**Four contrasts:** normalized lots/normalized tariff; dated lots/normalized
tariff; normalized lots/dated tariff; dated lots/dated tariff. Keep exact legacy
B, L, P21 and EN87 references as named controls. Do not optimize rates.

**Implementation.** Bind each archived option to exchange, symbol, expiry,
contract introduction/transition, lot, tick, observed volume unit, and dated
charges including exercise treatment where relevant. Store source URL/file,
hash, effective rule and resolved contract ID. Existing contracts can transition
differently from newly introduced ones. Date-only lookup is insufficient at
mixed-expiry transitions. SENSEX needs its own BSE evidence; NSE rules do not
establish BSE tariffs. Broker-specific fixed charges require the declared broker
contract, separate from exchange taxes.

First hold source intentions and prices fixed; then rerun quantity, affordability,
fees, fills and continuous capital. If a source itself used lot-based premium
bands, separately regenerate its causal source decisions under the dated spec.
Do not call post-hoc scaling a replay. Resolve unknown units as UNVERIFIED, never
silently use today's lot. Preserve the old normalized lane byte for byte.

**Controls/checks.** Circular transition fixtures for weekly/monthly contracts;
fee rounding and partial-order fixtures; full-premium reserve; volume lots versus
shares; buy/sell rates; same-price same-quantity fee deltas; missing-spec dates.

**Deliver.** Per-source actual versus normalized source/affordable/filled dates,
integer lots, gross/spread/fees/net, risk bound, marks and all changed admission
reasons. Separate verified common-date economics from incomplete full-calendar
coverage. If the true historical contract basis cannot be established, report
that directly and stop absolute historical wallet claims. A correction may help
or hurt; no successor claim comes from choosing the favorable lane.

## EN477 — Can the whole pipeline recognize an edge when one exists?

**Type:** end-to-end falsification and power, not market strategy.

**Four planted worlds:** no signal; moderate repeatable after-cost edge; rare
convex edge; a contemporaneous explanatory signal with no future edge.

Construct synthetic, explicitly labeled episodes with recorded receipt clocks,
legal next-observation orders, entire entry/exit tails, integer lots, fees,
finite depth and a consistent underlying/option quote path. Plant a visible
predictor at decision time and only subsequent price response. For the moderate
case plant expected one-lot net +250; for the convex case use 10% probability
of +4,000 and 90% of -100 before source-wide capital effects. These are test
worlds, not estimates for the real market. Let all returns pass through actual
fees/reserves. Match the design's causal source cadence and fit/gate schedules.

Run the actual dispatcher, cache, labels, fit/calibration, quantity, economic
gate and wallet/report path. Independently compute the known cash distribution.
Use 1,000 seeded independent panels of 200 expiry dates; also show sensitivity
at the actual funded cadence and sample length. Require nominal false-positive
control and at least 80% detection of the registered moderate effect for the
named final test; report rare-tail power rather than asserting it must be high.
The full selection pipeline, not one coefficient, is the tested procedure.

**Adversarial fixtures.** Shifting future fields must change labels but never
past decisions; truncation invariance; label-cap mismatch; policy binding;
offset fitted on gate dates; canceled dispatcher; missing exit; aliases; cached
contract/quantity mismatch; three-way fill-model population differences.

**Stop.** Failure to detect a clearly supported planted edge blocks conclusions
about that pipeline's market failure. Fix only a demonstrated defect, preserve
failed runs, re-freeze and rerun the matched controls. If null and planted worlds
work, do not keep blaming the simulator because real forecasts lose. Synthetic
power does not prove the real data contain an edge.

## EN478 — Which good parts belong together?

**Type:** source/management attribution and minimal candidate distillation.

**Four contrasts:** source {P21, B} × exit kernel {P21, B}. Both source policies
are exact archived identities, not newly tuned trend thresholds. Keep L, EN87,
full native P21 and full native B separately as archive controls.

**Mechanism.** Previous 'runner helps' and 'runner hurts' statements came from
different entries and positions. Use exact source intent clocks/side/contract,
common initial quantity and the same capital contract to test that interaction.
Request exactly two lots, entering only when those two lots fit the current
headroom, ticket ceiling and 10,000 total reserved-loss ceiling. Otherwise skip
this diagnostic intention; do not size it using prices at a later source's
entry time. No cheaper-strike substitution or additions. The exact one-lot
mechanics/reference lanes remain controls: a one-lot position cannot sell half.
Serialize split-rounding, profit anchor, runner and stop precedence explicitly.
Report how much of the source universe the two-lot constraint excludes.

An exit kernel cannot import the other source's future signal. If its required
state has no meaningful mapping, mark that comparison unsupported, not a new
zero-return row. Differences in expiry clocks are explicit and deadline-safe.
After fixed-intent isolation, rerun the complete sequence: earlier sales can
admit later losers as well as winners. Native full-policy controls retain their
own original additions and quantity, and are not called exposure-matched.

**Controls.** Exact references, shared-clock/contract matched quantity, source-only common
campaigns, newly/exclusively funded campaigns, native versus isolated no-add
policy. Deduplicate against past archived effective policies before scoring.

**Learn/stop.** Report source main effect, exit main effect and interaction on
paired dates, gross/net and downside, with contribution from the best 1/2/5 dates.
No global switch from 'best exit' on each historical date. At most one simple
composition can proceed, selected only on earlier data. If performance changes
only because more premium was spent, classify it as exposure, not smarter entry.

## EN479 — Does the calendar gate reject a sparse profitable source by design?

**Type:** selection design and abstention diagnosis, not a new signal.

**Four gate designs:** existing ten-calendar-date gate; sixty-calendar-date
gate; first five independently funded calibration dates capped at 120 calendar
expiries; first ten funded calibration dates capped at 120 expiries.

Apply to exact deterministic B and L sources first, without retraining price
models or selecting threshold variants. Calibration closes only after the last
counted day's full outcomes mature. Count dates and campaign outcomes before
asking whether their aggregate is profitable; never stop as soon as P&L is
positive. Include all losses/no-trade days in elapsed returns. A calendar cap
without sufficient events is INCONCLUSIVE, not an economic fail.

Keep the old support requirements unchanged in the exact legacy control. For
new event-sized designs, freeze their inference/qualification criterion from
EN477's null/power study before reading market output; a positive sum alone is
not statistical evidence. The gate may postpone or reject action and cannot
qualify a model with missing support. Test fixed ungated source as a diagnostic,
not an automatically approved alternative.

**Controls.** Common first eligible date and subsequent outer dates, ungated
exact source, exposure/activity-matched random veto, gate turnover, fit age where
a later model transfer is proposed. Fit and offset history must end before
calibration; any transfer to D20/D40 requires a separate complete-policy freeze.

**Learn.** Separate economic rejection, insufficient support, numerical failure,
unverified instrument, cash refusal and no signal. Quantify true/false rejection
under the planted worlds as well as historical outcomes. Do not relax a floor
because a previously studied winner was missed. If the elapsed sample needed is
years, report that; more CPU cannot replace the missing independent outcomes.

## EN480 — Is the existing B/L lead executable at its claimed price?

**Type:** implementation/selection audit; continuance of native validation.

**Four contrasts:** source {B, L} × order handling {immediate marketable limit,
original source-specific cap}. These retain source intent times and original
management; no new entry model or limit threshold. Compare exact M controls.

Use complete synchronized received futures/index and option depth streams at
the actual intended contracts, plus true one-second trade history as a separate
S tier when present. Resolve event time, receipt, decision, submission and first
eligible later packet. Fill bought lots from asks and sold lots from bids with
visible capacity consumed once; a hypothetical resting order never joins the
real queue. Do not equate a trade touching a price with confirmed limit fill.

First compare identical intentions under M/S/Q. Then rerun full policy because
nonfills and different exits alter subsequent entries/cash. Decompose P&L into
common orders at equal quantity, common-source different fills, exclusive orders,
and subsequent scheduling effects. Measure tail coverage and true data age.
Use deterministic 0/1/5/10-second delay sensitivities on available Q, distinct
from a coarse one-minute M stress. Missing tails remain missing/unresolved.

**Stop.** If complete Q is unavailable, publish one feasibility receipt and
leave economic variants unopened. If minute gains depend on unobservable open
prices or lagged-volume capacity, downgrade them; do not tune the spread model
until a historical lead returns. A passing Q simulation is still not an
exchange-confirmed fill or forward economic qualification.

## EN481 — Component innovation after the index move is already known

**Type:** conditional information test. **Lineage:** continue blocked EN468;
not a new independent idea merely because it has this number.

**Four contrasts:** component basket {verified dated index weights, explicitly
fixed top-ten basket} × completed observation horizon {30, 60 seconds}.

Require actual synchronized component observations/receipts, index/futures and
candidate option evidence. Freeze the fixed-basket identities from the dated
top-ten list available before each fit window, retaining them through that
outer block. This lane is its own signal, not a claim to reconstruct the
historical official index. No current-membership backfill.
Read corporate-action/unit/coverage evidence before financial modeling.

Estimate expected component return from already observed index/futures change
on earlier dates; construct the weighted residual. Freeze a small direct-net
linear head using residual, constituent dispersion and its lagged change, plus
the unmodified reference features. All forward outcomes begin after every
input is available and the order can arrive. Predict paid one-lot twenty-minute
outcomes, not same-window index response. Forty minutes is a locked transfer
diagnostic, not another selection grid.

**Controls.** Aggregate-only head on identical decisions/dates; random/noise
basket with matched dimension; intentionally delayed basket; leave-largest
contributor out; stale-mask control. No activity-mismatched 'beats chance' claim.

**Advance.** Incremental paid ranking must hold in both fills and actual Q/S
coverage where claimed, with date-level uncertainty. No new basket data means
BLOCKED, not zero-alpha evidence. A first-received residual is genuinely more
information than another transform of the index; a same-bin correlation is not.

## EN482 — Is option repricing information or just an asynchronous stale quote?

**Type:** conditional received-option information. **Lineage:** EN75/370/451
ideas under an explicitly different observed clock; not another minute-feature
rescore.

**Four contrasts:** peer statistic {parity-forward innovation, cross-strike
premium residual} × last-data-age ceiling {2, 5 seconds}. No new provider rate
assumptions or scheduler changes are authorized by this proposal.

At each received decision packet form an as-of book from preceding packets
only. Match expiry, exercise style and strikes. Subtract contemporaneously
observed future/index response estimated on earlier dates. Exclude the intended
traded strike from the peer statistic. For the residual lane use observed
matched-moneyness peers; do not price synthetic fills from Black–Scholes. A
Greek/surface approximation may define an explanatory residual, with bounds
and missingness explicit, but cannot manufacture a historical contract.

Fit a small incremental direct-net head and compare with the unchanged
aggregate/reference model on identical observations. The outcome is the later
executable bid net of actual ask, fees and permitted delay. Apply the fixed
twenty-minute action contract from EN481, without routing horizons after score.

**Controls.** Receipt-order replay versus exchange-time-only hindsight; same
matched timestamp without intended-strike quote; peer-time shuffle; explicit
last-trade-age mismatch; duplicate/frozen packets; underlying-only predictor.
Do not treat inferred parity level as an unpriced arbitrage.

**Stop.** If the relationship vanishes when stale/asynchronous observations are
removed, record a feed artifact. If top-ranked paid actions lose, do not rescue
the rule by selecting only a favorable strike/year. This family needs real Q
with complete tails; OHLC or unreceived snapshots are not substitutes.

## EN483 — Price impact versus information that survives our arrival

**Type:** conditional dynamic-flow information. **Lineage:** continue blocked
EN452/EN432; the old one-day static-imbalance negative is not a complete test.

**Four contrasts:** completed flow window {5, 15 seconds} × input {futures OFI,
futures OFI plus option response residual}.

Build best-quote event imbalance from the changes in displayed bid/ask prices
and sizes, scaled by earlier observed depth. Separately retain same-window
price response. Model *next* paid outcome after receipt/submission, conditional
on that already completed price response and the base model. For the second
lane add the intended option's received bid/ask response relative to its
underlying move, with no future quote. At most four incremental terms, fixed
ridge penalty and date-weighting as in PROTOCOL43.

Snapshot differences do not identify aggressor trades or cancellations. If
full messages/aggressor evidence is absent call this sampled OFI, quantify
missed intervals and do not name it actual buy/sell pressure. The original
Cont–Kukanov–Stoikov relation motivates a price-formation test, not a claim of
future option profitability [S4](SOURCES43.md).

**Controls.** Contemporaneous explanatory fit; next-window predictive fit;
price-only model; static imbalance; timestamp-shift negative control; future
receipt red-team test; dimension-matched shuffled input. Evaluate the complete
entry/cancel/sale path on matched observations, not a high contemporaneous R².

**Stop.** No complete supported quote sample, no economic test. Explanatory
power without post-arrival paid information retires this measured resolution;
it does not prove a nanosecond market maker has no information.

## EN484 — Manage a winner using new information, not its known historical peak

**Type:** conditional management experiment, not new entries or added leverage.

**Four contrasts:** next decision horizon {1, 3 minutes} × incremental information
{supported EN482 residual, supported EN483 residual}. Open only after that input
exists and has demonstrated earlier-date paid content. Do not train on an
unsupported precursor because a management slot is available.

Use frozen exact B entry/quantity and its native exit as control. The primary
policy has one checkpoint H minutes after the actual fill, forecasting the
next H minutes, where H is the registered one- or three-minute horizon. If the
native exit happens first there is no checkpoint action. Learn the
incremental value of holding to the next checkpoint versus liquidating at the
current executable bid. Labels include additional sale costs and actual later
sale evidence; entry premium/entry fees are sunk and are not charged again.
All training labels mature strictly before the next fit. One campaign's
checkpoint weights sum to one; independent dates, not thousands of seconds,
determine support. Minimum thirty earlier independent campaigns, at least ten
positive and ten negative continuation outcomes; otherwise INCONCLUSIVE_SUPPORT.

Policy closes only when the calibrated upper bound for incremental holding
value is below zero and the reference is not already exiting. It may never
delay a reference risk/flat exit. No buy, flip or add is authorized by this
management policy. The bound method/coverage must pass EN477's simulations and
be fixed before real outcomes; pointwise coverage does not imply repeated-look
coverage. The primary single checkpoint avoids an unregistered repeated-look
policy. Do not label it continuous protection or add more checkpoints after score.

**Controls.** Unchanged B, same elapsed-time sale without new information,
constant continuation mean, original stall reference, source- and quantity-
matched losses saved versus winners cut. Include delayed/absent-bid and restart
stress. No claim that a stop guarantees a price or a profitable floor.

**Learn.** Can observed loss of information justify an early sale without
systematically amputating tails? An under-supported held-state model was a
repeated prior mistake; do not make it again. If no input qualifies, no cell
receives a monetary score.

## EN485 — One final comparison that can actually be disproved

**Type:** integrated research and prospective validation, not forced successor.

**Four contrasts:** audited B only; one eligible source alone; shared wallet
FIFO with B; shared wallet B-reserved priority. Exact B and mechanism-repaired
B are separate controls. At most one auxiliary and one management alteration
can enter the final comparison; no Cartesian selection over all successful
switches. A management-only change is evaluated as B versus changed B, not a
fictitious second independently funded book.

Choose eligibility/identity from earlier data only under the criteria in
PROTOCOL43. Preserve source-specific entry limits: never impose L's no-chase
on P21 by default. Apply audited dated specifications, EN461's clock contract,
actual free cash and the shared full-premium risk ledger. Demonstrate real
historical conflicts or label priority behavior untested; synthetic fixtures
prove mechanics, not economic coexistence.

Then register at most two frozen prospective hypotheses before new dates:
audited B is one, if still economically plausible; the simplest supported
increment is the other. Save predictions, input/receipt identities, refusals,
intents and execution-model outcome before later research sees them. No-trade
is a zero opportunity day only when required evidence was available. Missing
data are missing, not zero. Paper fills remain hypothetical.

Freeze the economic effect, date-level power calculation, maximum elapsed
review window and stopping rules before observation. Review date counts are
not profit targets. A tail sleeve is evaluated as a tail sleeve, with explicit
drawdown and survival limits; an income claim needs repeated independent paid
days. No broad successor is announced merely because an old-data p-value or
net total looks attractive. If no policy is eligible, record that and stop the
branch. No live/shadow deployment, export or acquisition occurs automatically.
