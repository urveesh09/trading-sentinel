"""Preserve R1; write exact focused R2 repairs for independent reconsideration."""
from pathlib import Path

here = Path(__file__).resolve().parent
text = (here/'PROPOSAL.md').read_text(encoding='utf-8')

def change(old, new):
    global text
    assert text.count(old) == 1, (text.count(old), old[:100])
    text = text.replace(old, new)

change('2026-11-28; Codex acting as the refreshed family-planner. Base Dev b8b523ad.',
       'Revision2, 2026-11-28, after Claude R1. Original proposal/review preserved.\nCodex acting as the refreshed family-planner. Base Dev b8b523ad.')
change('### 3.2 Physical quantities, costs and account', '''### 3.1a Menu census and the actual estimands (V1)

Before money, count distinct observed strikes per right and their first-observed
clocks on exposed dates. Row counts alone do not certify the number of contracts.
At each cue report menu class (multiple versus single observed strikes per right),
signed strike distance in dated increments, and whether both selected rights share
a strike. UNKNOWN_INCREMENT remains unknown. EN570's route money is DATA_BLOCKED
until its actual distinct-route/common-episode census passes the normal gate.
Dense menus are not assumed merely because an archive is large.

The principal wallet question is the implementable nearest-observed policy under
that menu, NOT an isolated effect of time or an abstract direction predictor.
Retain the full available-menu source; do not add a universal moneyness trading
filter merely from the row-count inference. For direction/contract attribution,
predeclare a near-menu cohort within two evidenced strike increments of the
then-known spot, and require the same strike for paired call/put analysis. Report
near/far and sparse/multiple menu strata, and an explicit unsupported comparison
if the cohort lacks3 dates/10 episodes. These are fixed reporting cohorts, not
a router that selects the profitable bucket. Do not infer pure signal accuracy
from unequal-premium opposite option payoffs. Add a separate480s signed index
close-change diagnostic at the decision clock when its endpoint exists; it is
neither an option fill nor P&L. Keep missing endpoints unknown.

For first-break versus later-return joins, the return and its later moneyness are
post-break facts. They may describe the matched retrospective cohort, but may
NEVER filter the executable earlier first-break orders. Publish all-break books
and common/exclusive fills. EN573 time-window net is a policy result with its
observed moneyness distribution, not a causal time-of-day effect. No claim that
morning versus afternoon alone caused a gain. No search over the two-step band.

### 3.2 Physical quantities, costs and account''')
change('At each scheduled selection clock t from13:00 inclusive to15:00 exclusive,',
       'At selection clocks13:00:01,13:01:01,...,14:59:01 (phase1),')
change('Require H>L, strict complete native-second index aggregates and all consecutive\nminutes.',
       '''Require H>L and eleven consecutive clock-minute aggregates under one
registered index-feature coverage mode. In batch E count STRICT (all60 native
seconds/minute) first. If STRICT offers valid feature+at-least-one-right selection
clocks on at least3 exposed dates with at least10 selection clocks per date, use
STRICT for that index in all primary families. Otherwise use the predeclared
OBSERVED_PARTIAL fallback: at least54 observed native seconds per60s segment,
first source start within5s of segment start, last source end within2s of segment
end, no adjacent observed source starts more than5s apart. Require these checks
for each of the11 segments, retain leaves/last_source_end and actual gap witnesses.
No filled missing seconds. Aggregate extrema are observed extrema, not certified
true extrema. If even fallback cannot support the same3-date/10-selection-clock
coverage gate, that index is DATA_BLOCKED for these features. This choice uses
availability counts only, before returns/P&L; never switch because strict money
loses. All later contrasts on that index use the selected identical mode, and
STRICT/fallback counts remain in the report. Other family-specific action gates
still apply. Native option execution is never synthesized from partial bins.''')
change('no post-cutoff catch-up.\n\nAccount:', '''no post-cutoff catch-up.

The shared bar executor adds its own entry freshness requirement: with1s
feature_seconds the latest available option bar must satisfy its strict1s age
test at admission, even though selection/break prechecks allow5s. Its safety
stop/target checks also require a newly available mark under the1s cadence.
Declare and count this stricter gate, including NO_FRESH_COMPLETED_OPTION_BAR,
stale safety-mark skips and each right's coverage. Do not privately relax it
to5s. The1% ceiling can adversely select first-break fills that stall/dip after
the cue; report ceiling nonfills and never equate a positive retest-minus-break
book with an unconfounded predictive advantage.

Account:''')
change('simultaneous opposite right at the R-S\nreturn, frozen from the same original selection clock with its own break-time\nceiling.',
       '''simultaneous opposite right at the R-S
return, token frozen at the same original selection clock, but ceiling from
its own fresh available close at the return decision×1.01 tick-down.''')
change('using the preceding300 complete one-second index bars and660 for ten adjacent\n60s true ranges, aligned to the refresh clock and ending≤t−1s.',
       '''at clocks13:00:01,13:00:11,..., using five and eleven consecutive60s
segments ending exactly t−1s for range and ten true ranges. Apply the same
registered STRICT/OBSERVED_PARTIAL segment rules;660s is the eleven-segment
window, not a demand for660 observations in fallback mode. At phase1 minute
refreshes these segments exactly nest the R-S clock-minute features. Synthetic
tests must prove this identity; no59s recency advantage hidden in the contrast.''')
change('complement\nepisodes lacking that evidence.',
       '''complement
NOT_ACCEPTED_COMPLETE episodes lacking that evidence despite every native
interval between break and first return being observed. Any missing interval
in that interval produces UNDETERMINED_GAP, excluded from both subgroup arms
and reported separately (baseline still observes its registered gap rule).
Thus data gaps cannot masquerade as negative acceptance evidence.''')
change('The\nstrict60% value is a predeclared old trend premise, not fitted on new money.',
       '''The
60% value is inspired by an exposed EN241/EN275 controller parameter, NOT an
independently established effective ER cutoff. The written index-only formula
above governs. In plans23.trend_events the old gate delegates to
signals22.router_states: raw TREND is ER>b+w (b=.60,w=.10 means ER>.70), agreeing
index/futures signs, two consecutive confirmations and a3-minute transition
interval. hooks26.trend_holds also checks same-signed index/futures moves.
Those inputs and state machine are absent here, so do not claim identity or
inherit their profit figures. This is one explicitly unproven exposed
source-specific efficiency partition, not a reproduction of EN275. Both
indices remain separate; old SENSEX loss/latency weakness is not waived.''')
change('while the episode is valid.\nAt that **same failure clock**, buy original direction versus the frozen opposite\nright, each with its own original break ceiling.',
       '''with availability clock strictly before min(break+120s,15:00); any>5s
index gap terminates the episode. Anchor is the original break clock.
At that **same failure clock**, buy original direction versus the frozen opposite
right. Both tokens stay fixed from selection, but BOTH ceilings use their own
fresh available option close at that failure decision×1.01 tick-down. This
same-clock direction contrast must not starve the appreciating opposite by
keeping its earlier break ceiling. R-S remains a distinct clock/limit control.''')
change('**Gate/attribution.** Default actionable support and count common/exclusive',
       '''**Gate/attribution.** Current permitted stage is count-only. Monetary routes
remain DATA_BLOCKED until actual menu/exposure and dated increment census finds
at least3 dates/10 distinct-route actionable episodes per supported comparison.
It may become a dense-date pilot restricted to those actual dates under this
predeclared gate, never a claim about all151/127 dates. Default actionable support
and count common/exclusive''')
change('**Implementation/stage.** Matched purchases first, then whole books to measure',
       '''**Implementation/stage.** Reopening of retired early profit-taking is limited
to an observed index-state stall plus fee-positive condition on a different
source; a fixed earlier premium target has not been rehabilitated.
Matched purchases first, then whole books to measure''')
change('Shared `matched_purchase` currently serves Q; a small\nopt-in S matched-purchase evaluator needs separate parity/tests before paired\ncash results.',
       '''Shared `matched_purchase` currently serves Q. Add a small
opt-in S matched-purchase evaluator AND a position-aware bar exit callback
carrying actual confirmed entry clock, units, paid premium and charged entry
fees. The old callback signature/default remains unchanged. Expose read-only
filled state and the frozen fee context, never private future rows or a second
policy-owned fee/cash ledger. Both extensions need separate parity/tests before
paired cash results.''')
change('a claim those failures disappeared. Research inspiration:',
       '''a claim those failures disappeared. LINEAGE43's retired short-horizon candle
prediction and ANATOMY4 EN30 remain negative priors. Actual EN437 core40
event_episodes already used minute-close directional changes/overshoots with
noise/cost thresholds and20-minute reset. This is NOT conceptual novelty;
the sole reopening case is the genuine native1s causal observation/action
contract with one frozen ATR threshold and symmetric paired sides, not a new
learned candle forecast or an overshoot parameter search. Research inspiration:''')
change('then and buy either the new direction or its opposite (separate wallets),1%',
       '''then and buy either the new confirmed direction (call on an up change,
put on a down change) or its opposite (separate wallets),1%''')
change('measure aggregate date-wise paid continuation versus reversal, turnover/fees\nand delayed entries.',
       '''measure aggregate date-wise paid continuation versus reversal, turnover/fees,
the clock distribution of ALL events and the first six admitted intents,
and delayed entries.''')
change('**Gate/extension.** Many recorded menus may not exist in the morning.',
       '''**Gate/extension.** Use the SAME09:30–15:00 session calendar for all S studies
from the outset, with each policy enforcing its declared window. The common
R-S callback ignores early calls with no state mutation until13:00:01; show its
afternoon cue/intent hash matches when run from an afternoon-only calendar.
EN572 may seed at12:50 within this common calendar; do not pass a `first` clock
later than the engine's entry_open. The all-day source can carry an active
episode across11:00/13:00 as specified; standalone-window sources cannot admit
after their own cutoff. This avoids pretending a changed calendar is an old
reference. Many recorded menus may not exist in the morning.''')
change('1. Close existing validator batch A',
       '1. Preserve the obligation to close existing validator batch A')
change('New batch E: EN564 bridge + count-only date/exposure/coverage roster.',
       '''New batch E may run independently of A–D because its new normative S rules
and already-PASSed shared executor do not depend on the unsettled EN555-C rule.
EN564 bridge + count-only date/exposure/coverage roster and actual menu census;
dated lot/tick/increment evidence table with contract-specific circular/master
references is a required deliverable gating dated S money.''')
change('3. Batch F: EN565–567.',
       '''3. New money waits on batch E, the applicable new-family review repairs and
its own count gate. It does not wait on unrelated old-family validation. Any
family that imports an old disputed policy must instead name and clear that
dependency. Batch F: EN565–567.''')
change('EN564 has no new price policy. At most278 presence\ndates before actual exposure/coverage pruning,',
       '''EN564 has no new price policy. Metadata has278 presence dates, including
two reserved; at most276 can enter exposure/coverage pruning, and possibly far
fewer after UNKNOWN_EXPOSURE and dated-unit checks,''')
change('maximum19×278×6=31,692 session records,',
       'maximum19×276×6=31,464 session records,')

(here/'PROPOSAL-R2.md').write_text(text, encoding='utf-8', newline='\n')
print('R2 written; R1 remains unchanged')
