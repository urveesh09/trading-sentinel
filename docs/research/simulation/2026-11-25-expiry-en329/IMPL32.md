# Implementation contract and pre-score clarifications

This folder implements the plan beside immutable engine31. No runtime change.
Minute-compatible economic/addition families receive the full old cohort;
second-only hypotheses receive the five supplied sessions with full/partial
coverage labels. No seconds or morning chains are invented for older years.

Clocks:retain the existing native adapter's conservative candle-start c,
completed c+1,observation decision c+2 convention. Actual buy/sell arrival at
decision+1/3/10sec is independently checked against raw arrival-bar time.
Every3/4/8-minute window remains elapsed time. Sources use2sec observation age.
Native baseline policy reads use completed-minute clocks;new exit cadence is
explicit. Polling must not multiply minute confirmations.

EN329's plan requirement for identical **all** order intents under changed fills
is overdetermined:exit/add intents depend on whether,when and at what price the
counterfactual entry filled. Preserve source event clocks and the policy input/
evaluation clocks exactly;allow causal position-dependent intents to differ.
An exact locked-intent diagnostic is separate from a full strategy replay.
Never force a sale from a historical campaign that did not fill.

Native execution remains a declared bar participation/spread proxy,not depth or
broker fills. Dated lot/master tradability is unavailable;normalized65/20 lots
are explicit. Volume unit checks must precede capacity use:positive option
volumes are exact65/20 multiples with those minima;the provider identifies
interval OHLCV as traded volume. Test noncumulative behavior separately. A
capacity estimate from bar volume still cannot establish available ask/bid size.

Parent raw plans and economic fits are reproduced from the frozen functions.
Native-specific management wrappers replace index-count windows with elapsed
lookups;minute calls with no new key delegate exactly. Same-side paid additions
retain original R0,age and their single-lot full-fee reserve. Morning detectors
run from actual full-session warmup without resets at tested window boundaries.

All statements here precede new P&L. Further demonstrated implementation
corrections before the source freeze are recorded with their test evidence.

## Pre-freeze corrections and evidence

The first mechanics run found a mistaken P21 reference spelling;the actual archived
identity is REF30:REF29:P. The second found the artificial flat-price test could
not fill adverse execution inside the unchanged1% cap. The fixture now supplies
explicit oscillating bars;trading thresholds were not changed. Count-only run1
caught duplicate `limit` keyword composition on an active delayed-entry day;the
plan merge is corrected and an active-Nov9 regression added. Earlier failures
and logs remain. No new financial score was inspected.

All13 final mechanics tests pass,including all62 native cells under three fill
models/two delays/reduced budget,full-record default-off parity,original add
center money parity,future perturbation,distinct elapsed confirmations,restart
and actual writer. Native reference exit neighborhoods retain their W/u settings.
Morning router and CUSUM run a full-session clock without resetting at each
window. Native P21 is explicitly not adapted;its archived minute reference is
still fully reproduced. Source declared dates/lots remain normalized research,
not verified historical broker tradability.

## Matched controls and input coverage

EN333 receives an explicit C10/no-add/native-exit control and same-window LINEAR30
comparisons,so a curvature effect is not confused with another hold/size/window.
Both controller versions of B are scored for every add/portfolio comparison.
EN327:0007 supplies the larger upfront,no-add capital contrast;it is not falsely
called identical lot exposure to the paid-add path.

Native NIFTY's two request-complete dates(Nov3/9) form a declared conditional
two-session sequence. Partial October27 is separate NIFTY_PARTIAL and cannot halt
that sequence. SENSEX native rows remain partial due sparse futures;BOTH is a
partial five-session portfolio proxy,not a full-year or qualified shared account.
No data were dropped based on profit. All five days remain independently scored
and stressed. Older-year seconds and new packet-depth matching remain unavailable.

Further pre-money review fixes exact delayed-order anchoring after ancestor
wrappers,and reserves initial submission counts as well as money in EN338.
Without the latter,failed auxiliary attempts could consume the shared six-order
ceiling and block parent adds despite reserved cash. NONE/OFF must reproduce B
bank/marks on all five native dates and all three fill scenarios. The fixed
composition has at most two initial attempts per stream plus paid parent adds;
the separate absolute six-buy ceiling stays intact. Count-only artifacts are
rerun on the final source;old count runs remain in local logs.

Parent reservation5000 is a minimum allocation,not a universal5000 maximum.
With no auxiliary,parent keeps the entire actual daily authorization;with an
auxiliary it keeps budget minus the fixed auxiliary allocation. A dedicated
test covers4000/8000/10000 budgets. The IDLE_RESERVE control isolates the cost of
partitioning capital from the auxiliary's trades. This clarification precedes
money and fixes a potentially hidden parent cap even when NONE/OFF was selected.
