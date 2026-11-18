# Round 11 implementation contract — written before the new score

Scope: the owner's ten families EN126–EN135, 140 cells in the proposal and
families11-proposed.json. This supersedes only the proposal's NOT IMPLEMENTED
status. All prior freezes/results/registrations remain read-only. Research in
Dev, branch codex/production-correction-hedge-p0. No strategy promotion,
download, credentials, runtime/configuration/migration or Production changes.

## Files and architecture

round11.py imports frozen round10/9/8/7 offline. data11.py reuses sealed price/
OI books and completed-bar signal preparation without fitting the unused HMM.
families11.py binds every cell, dependency, reference and named control.
engine11.py reuses original admission, cost, reservation, stop/target and fill
functions in a new explicit pending-order state machine. policies11.py contains
new contract, management and event policies. learn11.py builds prior-date-only
counterfactual action labels and a small shrinkage controller. packet11.py is
the packet-only EN131 admission state machine. run11.py preflights, freezes and
scores once; test11.py and verify11.py validate mechanics and artifacts.

Stored state includes pending buys/sells, actual fill clocks, open parent,
closed parents, cooldown, buy intent/admission count, loss allowance, controller
memory and continuation watch. JSON snapshot/restore must preserve outcomes.
Every change of profile is decided while flat and committed to controller memory
only on actual entry fill; no precomputed ignored-event state changes.

## Binding resolutions (pre-score)

1. Common risk is the proposal's 2500 daily allowance and maximum three lots,
   two admissions/two buy submissions, one open parent. B2's 2x put preference
   increases the legacy target size before clamping to three lots and shared
   room. Thus it can differ from EN122 cells that allowed up to six put lots.
   Record the clamp; do not require false parity. Completed closed-parent net
   losses including charges consume the daily allowance. A full parent's reserve
   remains committed until closed, conservatively including after partial sales.
   Profitable parents do not increase the allowance. No entry while exit pending.
2. Reuse en_lab6._exe (not the flawed _exe7 delay). Sell delay is an order due
   clock. Fill, cash, inventory and cooldown move only at actual execution. A
   partially filled target keeps its remaining intended target quantity pending;
   native no-delay parity is assessed where original semantics match. Any
   resulting partial-order semantic differences are reported, not hidden.
3. For EN127 native hard protection remains. Net floor and age cap may additionally
   exit a runner; they cannot cancel an existing stop/flat exit. Runner age starts
   with its first partial target fill. Whole-parent net uses realised proceeds,
   sunk buy fees and current bid liquidation minus the remaining sale charge.
4. EN128 uses observations completed by the decision and entry-decision ATR.
   Its futures uncertainty is the median absolute 3-bar change over the thirty
   changes ending at the entry decision (requires33 bars). OWN_OPTION needs the
   same held instrument at t and t-3. Checkpoint extends once by four bars. The
   progress/no-net-profit and prior-rate random-assignment controls are explicit.
   Random probability uses outcomes-blind eligible signal-window progress on
   dates before100; there is no winner-dependent rate calibration.
   During the first100 dates, only the already-completed part of that training
   window is available. The futures-only EN132 control needs20 earlier dates;
   this warm-up is reported, not treated as an execution failure.
5. EN129 NONE does not need OI. Missing required OI blocks the affected direction.
   B2 and required-gate variants are unavailable on SENSEX. No substituted B1.
6. EN130 response fit uses original close-price proxies, never fitted fill prices.
   A scenario exit uses modelled premium minus inherited half spread and real
   order fees, its entry uses current ask. Rank per lot before quantity allocation;
   all-negative ranks still choose a contract. Missing all fits falls back to
   legacy. Scenario losses never determine the hard reserve.
7. EN131 requires20 synchronized expiry sessions. Existing recorder evidence has
   only one expiry, so no historical P&L is scored. The implementation tests
   deadline, revalidation, bounded depth walks, pending cancellation reservation,
   second-attempt limits and post-arrival freshness. No queue fills are claimed.
8. EN132 nearest one lot is recomputed at each causal clock, then its own past
   observations are inspected. First qualifying event per side, five-minute
   separation; original chase limit and shared engine capacity apply. Random
   and opposite controls keep event clocks, but select their own direction's
   contract. A futures-only control uses prior100-window activity quantiles.
9. EN133 target-sale fill arms a four-bar watch with the target-decision futures
   level. A confirmed continuation can bypass ordinary five-bar cooldown; no
   same-bar re-entry. Native B0 signals/retries otherwise retain their eligibility
   and may use the second ticket. A watch does not create a third admission.
10. EN134 early available allowance is fraction*day_budget minus realised losses.
    After release, B2 alone supplies new entries and the whole remaining allowance
    is available. An early buy still pending at release is cancelled before fill
    (bar-level cancellation is modelled instantaneous at that decision). Existing
    early positions are managed normally. No budget reset. Controls include a
    greedy union and the same time partition without early reservation.
11. EN135 fits every20 completed covered expiry dates. At index100 it may begin;
    last60/expanding histories use only labels from earlier completed dates.
    Actions B0/native, B0/near1/bank100/12, B2/near/bank100/12, cash. Native B0
    means shared-money B0, not native E03.2. Each action is eligible at its own
    clocks. Per-action utility=(adverse net-.5*loss)/2500; date-balanced stump
    leaves need20 distinct funded dates and actions need20 funded dates. The
    unconditional action mean is the shrinkage anchor. Bootstrap200 date draws
    refit stump and mean; the standard deviation of their shrunk prediction is
    fit instability, not a confidence guarantee. Features:elapsed/90 and current
    nearest-one-lot friction/reserve. Missing friction excludes that event. Tie
    priority is B0, near-B0, B2, cash. A nonpositive supported score chooses cash;
    no supported eligible action falls back to B0 only at its own clock.
12. Exact duplicate old controls remain identified. EN126/129/130 and all controls
    are scored on every applicable NIFTY/SENSEX date; EN135 begins at100 with a
    persistent same-date wallet. Separate full-calendar references are never
    compared with its97-date path as though dates matched.

## Preflight, checks, freeze

Preflight has no P&L: counts source coverage, affordable signal opportunities,
distinct contract/action choices, nominal runner/extension/re-entry geometry,
new setup overlap and controller eligible dates. Inert/duplicate axes retain
their cells and their labels. No geometry revision based on money. Original
research audit files in this folder are not implementation evidence.

Before scoring: synthetic state-machine tests, hooks-off selected/full reference
parity, whole-lot fee/reserve identities, pending-exit price-prefix tests,
JSON restart with pending orders/open positions/controller state, future-tape
perturbation and prior-fit prefixes. A truncated pipeline rehearsal prints only
counts and identities. A committed freeze binds every imported source, registry,
control, proposal, this contract, data hashes, dates, procedure and environment.
Full score refuses changed manifests and any earlier start marker. Corrections
after score require a labelled superseding run, never silent rescore.
Source/procedure text hashes normalize CRLF to LF for checkout portability;
sealed SQLite database hashes remain raw byte identities. Pre-freeze interrupted
preparation attempts and fixture corrections are not scored strategy trials.

## Evaluation and nomination rule

All dates are already studied: descriptive development evidence only. Each
policy has independent ordinary/adverse/catastrophe sessions, and ordinary/
adverse continuous30000 wallets with nonresetting brakes and50% sweep. Show
all days, orders/fees, risk, open/unresolved, parent changes, per-year/index,
best1/2 removed, entry+1 and corrected sell+1 adverse stress. Matched mechanism
and deployable comparisons are distinct. EN135 is also compared with each
literal fixed component over dates100 onward; models persist across boundaries.

Exploratory forward-nomination eligibility (not production qualification):
- a CELL, with available sources, at least20 changed matched/added/removed
  parents against its declared deployable comparator;
- positive absolute adverse continuous wallet and no ordinary/adverse halt;
- positive paired adverse sum and nonnegative sum after removing its two best
  improvement days against BOTH its own base and B0 (same dates);
- positive improvement in at least3 calendar years and nonnegative2026 paired
  improvement against B0;
- entry+1 adverse paired improvement >0 against the same delayed comparator;
- EN135 must beat all its literal fixed components in adverse wallet and paired
  net on the same dates; no advantage claimed from an unsupported fallback;
- for claimed cross-index policies, no negative SENSEX paired sum (otherwise
  label index-specific, and it does not pass this joint nomination rule).

Rank unique eligible policy ledger hashes by their worse (own-base,B0) adverse
paired improvement without top2 days. Tie-break lower marked drawdown, then
stable ID. At most TWO unique proposals. Mechanism eligibility additionally
needs5 actually altered eligible decisions (for example target-reaching runners),
not20 unchanged entries. Five-parent benefits can be documented as exploratory
ideas but cannot bypass the frozen nomination rule. Independently rederive all
checks/ranking/unique IDs in verify11. No automatic forward deployment.

## Deliver and remaining work

Save results11.json, per-day/parent anatomy, every trial including unavailable,
freeze11/preflight11/test11/verification11, ANATOMY11, COMPONENTS11 and README.
Update shared guide/plan/checklist with actual scope for each implementation
commit, preserving unrelated dirty tails; regenerate atlas (runtime scope only).
Immediately verify commit/docs consistency. Rollback is research commits only;
old archives and Production stay unchanged. Do not equate tests with edge.
