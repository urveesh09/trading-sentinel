# Next-round implementation and decision contract

This is a proposed specification, not a source/data freeze or scored result.
Implement in a NEW research version; never edit round14 freezes/results to
make them match a new executor. Preserve the original pass/fail history.

## Work required before any new candidate P&L

1. Reproduce14's references, original raw financial ledgers and the separate
   actual-state annotations. Prefix/tape ownership and immutable signal caches
   must remain safe. Run discarded-prefix, restart and two-instrument isolation
   tests. EN168's inactive model cache context must not leak into a new test.
2. Write an explicit event clock: bar interval [start,end), observation complete,
   receive, decision, submission, arrival, actual fill. Define all minute ages
   from recorded fill timestamp, not row count. A missing minute consumes wall
   time. Preserve a LEGACY_CLOCK parity track; evaluate new policies and their
   own controls on the identical strict clock. Report any clock-only change
   before attributing it to the strategy. Do not fill a newly decided order
   with an earlier OPEN or use the arrival bar's eventual CLOSE to admit it.
3. Keep14's NORMALIZED track for comparability (NIFTY65,SENSEX20 units/lot,
   frozen cost schedule). Add a separately labelled DATED_CONTRACT track only
   where lot size/tick/session/fees are supported by dated contract identity
   and official evidence. Current lot sizes cannot be projected over2023–26.
   A calendar-date-only lookup is insufficient during contract transitions.
   Unknown contract attributes make that track unavailable, not zero. Do not
   overwrite14 or assert that normalized19x cashout is its exact historic rupee
   execution. Price multiples differ from normalized quantity/fees and wallet R.
4. Reconcile exact whole-lot principal, all actual order fees, reserved maximum
   fees, zero short inventory, no borrowed/swept cash, shared capacity and a
   pending exit that survives restart. No new order consumes the same market
   liquidity twice. Minute eventual volume remains a disclosed capacity PROXY.
   Capital/limits below are invariant in all candidates and controls.
5. Implement all80 nominal cells and controls. Do a P&L-blind preflight of raw
   signal episodes, affordable contracts, conditional state activations, failed
   fills, retry opportunities, quote coverage and economic aliases. No eventual
   winners, highs after entry or after-fee outcome may select a grid. Report
   inactive axes before scoring. Do not lower support floors when data is sparse.
6. Freeze effective settings, every imported source hash, interpreter/deps,
   data/calendar/contracts and exclusions, RNG seeds, controls, clocks and
   screens. Commit before candidate financial inspection. Checkpoint once;
   archive failures and corrections, do not delete started markers to retune.

No new providers, Production export, runtime services, broker, Telegram, Docker
or deployment are required by this planning slice. Data acquisition requires
its applicable guarded download/export workflow; a research idea is not proof
its missing evidence exists. EN179 can be UNAVAILABLE without blocking the
minute-data families. It must still receive a complete feasibility report.

## Invariant capital contract

30000 own-cash opening wallet,50% profit sweep, existing cumulative drawdown
brakes and4000 hard halt, no reset/forgiveness/topup.2500 maximum daily
full-premium+reserved-order-fee loss budget before existing drawdown scaling;
no raising it to improve results. Reserve actual whole lots at an intent price
upper bound and available cash. One parent at a time, at most3 aggregate lots
and2 opening buy submissions per day. Family one-lot caps override3. A retry
uses a submission; a failed intent does not replenish it. Closed profits never
increase the2500 daily allowance; losses reduce remaining risk. Exit fills,
partial fees and unresolved zero-value assumptions remain separate.

For normalized main N-derived entries use the exact prior native nominal room,
normally1250; shared early S/T keeps its own declared sizing. Never silently
swap between full-premium risk, planned stop loss and premium deployed. Report
all three. No short options/spreads needing margin in these ten families.

## Baselines, controls and source reuse

Reuse actual entry evaluator, selector, fee and reservation functions through
versioned wrappers. Do not invent a different E03.2 because its label is easy
to copy. Bind full effective settings, including call/put multipliers, time
stops and split/runner switches. Normalized N is a diagnostic reference, not
the only success benchmark. Own comparators:

-171/172/177: exact163:0008, one lot; native one-lot and simple long hold also.
-173/174: exact166:0004 on SENSEX; NIFTY transfer remains separate.
-175/178: unchanged per-index parent stated in FAMILIES.md.
-176: exact early-only S/T with identical size, plus shared/reserved controls.
-179: immediate depth walk on the SAME decision episodes and arrival clock.
-180: exact stronger per-index000 and every ablation.

Keep literal S,T,E03.2 and EN55 as external references, labelled when sizes,
legacy clocks or execution differ. Passing a matched component screen does
not prove it replaces those books. No mandatory requirement that a component
outperform unrelated external sizes; conversely no replacement claim from
beating a weaker normalized book.

Entry nulls use fixed five seeds20261123–20261127, session-level randomization
preserving opportunity/risk masks and side counts where applicable. One null
seed is not a significance test. Retrospective nulls are not deployable causal
policies. Never treat randomized bars/strikes as independent market histories.

## Evidence and reporting

Every candidate: full event ledgers, attempted/filled/missed episodes, bought
premium, gross option cashflow, spread/slippage proxy, all fees, filled realized
net, assumed/unresolved valuation, actual liquidation peak/MFE/MAE, worst
loss/giveback, exit reason, parent count and actual activated states.

Separate independent fixed-funding day economics from continuous wallets with
the original brakes/sweep. Decompose order of events, risk scaling, missed-by-
halt and refused reservations. Never add NIFTY, main SENSEX or older transport
cohort profits without a real common chronological ledger. Older transport
dates are inspected development data, not a new holdout. Include zero days.

Report each year/quarter, recent40 expiries, long/put split, net without best
1/2 days and paired incremental net without best1/2 improvement days. Remove
days from the fixed archived independent ledger; do not claim that deletes
that day from the continuous path. Any alternate deletion-path simulation is
separately labelled. Report actual3x/5x/10x SELL cashouts, never unfilled highs.

Execution: ordinary/adverse scenarios, strict clock, entry+1/sell+1-bar stress;
quote-specific .25/1/3s latency only when evidence permits. Candle-extreme
stress is a feasibility/sensitivity diagnostic, not a known live loss bound.
Use matched funded-entry subsets plus full opportunity intent-to-trade view;
do not compare only the fills a candidate conveniently obtained. Mark missing
evidence explicitly. No taking direction accuracy as profitability.

## Separate classifications, fixed before scoring

**INVALID:** clock/leakage/accounting/parity defect affecting the comparison.
Preserve failure; correct only demonstrated defects under a new disclosed
research registration. Never call an invalid financial result a strategy loss.

**UNAVAILABLE:** required fields/contract facts absent. **INCONCLUSIVE:** below
20 changed funded parents for entry/contract/allocation/execution, or10 actual
activated changed management states on at least10 distinct sessions for exits;
also fewer than two calendar years represented in development comparisons.
The quote execution family additionally needs20 eligible funded exits across
10 distinct expiries. Count financial changes, not different reason strings.
No loosening these floors after money is seen; small case studies still reported.

**MECHANISM_SUPPORTED:** mechanics valid and the proposed branch actually
changes supported decisions; not a financial pass. Can document fewer adverse
fills or a larger retained tail with insufficient statistical reliability.

**DEVELOPMENT_CANDIDATE:** adequate support; positive ordinary/adverse continuous
net, no halt; positive adverse independent paired gain and continuous gain
against its own strong comparator; no greater adverse marked drawdown;
recent40 paired>=0; entry+1 paired>0; positive independent net after removing
its best day AND positive paired gain after removing its best improvement
day. Quote family uses its qualified latency stress instead of artificial
minute-delay claims. These stricter NEW screens do not rewrite14's result.
At least two-thirds of finite immediate grid neighbours must have paired
adverse gain>0 (a descriptive stability screen, not independent confirmation).
List all failed gates; stop at none of the intermediate labels when money fails.

**TAIL_RESEARCH_ONLY:** a valid tail-extraction gain that fails best-day removal
or reliability gates. This is a useful outcome, explicitly not a steady-profit
candidate. **CAPITAL_PATH_ONLY:** wallet gain without positive independent
paired economics. **RISK_TRADEOFF:** lower marked DD but less profit; report its
Pareto position, not superiority. All other supported financial failures FAIL.

176/180 must additionally beat their own early-only/000/component controls.
For180111, require positive paired gains against000,singles and leave-one-out
masks, with equivalent contracts/capital and no higher adverse marked DD than
000. No post-score component swaps or stronger baseline exemptions.

A **full-book replacement claim** additionally requires ordinary and adverse
net above the strongest relevant existing book and no worse adverse marked
drawdown, on comparable budgets/clocks; report the entire profit/risk frontier.
No new-data qualification can be granted from any development gate here.

## Selection, inference and forward evidence

All current sessions have been studied, and the researcher knows their big
winners. Chronological/purged resampling is a stability diagnostic, NOT restored
unseen data. All80 trials, controls, aliases, earlier rounds and human-selected
components must be disclosed. There is no valid claim of controlled false
discovery from simply applying a5% per-cell test. Date-cluster intervals are
descriptive unless a pre-calibrated full-search procedure is registered.

At most TWO unique economic DEVELOPMENT candidates across this round/indices.
Rank passing cells by adverse independent paired gain with its largest positive
day removed, then lower marked DD, then lexicographic ascending ID. Deduplicate
full financial ledgers. Two parameter labels with the same trades are one idea.
Do not nominate a noneligible control after seeing its money. If none pass, no
nomination is a complete and acceptable outcome, not missing implementation.

A later forward registration must freeze policy/data/availability/execution
and sequential decision rules before the next unseen session; no automatic
promotion or new collection in this plan. Count actual trades/management states,
not just20 dates. Require an economically justified sample/precision plan;
20 trades is an activity floor, not guaranteed power. Paper order books still
do not place our order in an exchange queue. A measured lower-bound/higher-
cost execution result and independent fresh evidence are needed before any
claim of reliable superiority. Profit/gap protection is never a guarantee.

## Required implementation tests and final artifacts

Before freeze: parity and source isolation; no future-bar features; true elapsed
time over missing bars; call/put symmetry; same events with other policies;
all80 synthetic paths;10x call AND put realised exits; whole-lot affordability;
fee-aware gap floors; retry budget exhausting2 submissions; persistent pending
exits; partial depth consumption/restart idempotence; duplicate aliases;
missing OI/futures; no quote sequencing/clock reversal. Exercise each branch
and its negative counterexample, not just checking its function name.

After score: independent ledger cash/fees/quantity/reserve and wallet verifier,
independent marked-equity reconstruction, per-family fresh-process samples
plus EVERY reported lead, original source/data hashes and every frozen gate.
Archive all ledgers, input inventory, freeze/errors/checkpoints, activity map,
exact commands/exit codes, ANATOMY15.md, COMPONENTS15.md and failed-cell table.
Document unchanged runtime/configuration/migration/deployment state. Update the
shared docs and immediately verify every implementation commit. Keep unrelated
dirty work out of the commit. Never equate checks passing with profitable trading.
