# EN slot lessons: what was good, what was bad, what not to repeat

Hand-written judgment for the expiry research slots EN01–EN573, as of
2026-11-28. The per-slot index is [EN_REGISTRY.md](EN_REGISTRY.md), generated
by `build_en_registry.py`. Planners and verifiers should read this page first,
then grep the registry for the nearest prior slots before proposing a family.
Every line here is exposed-history evidence from the cited round, not a
qualified profit claim.

## The one-paragraph history

About 570 slots were spent. The deployed pattern is still **E03.2**. The best
preserved research leads are **P21** (NIFTY OI-source entry plus expression and
adds; strongest dated-cost lead, but negative in NIFTY 2026 and after removing
the best date), **B** (archived trend reference, positive in its own model but
very sensitive to dated lot sizes), **L / EN275 no-chase** (helps the trend
stream, hurts P21), and the newest **EN527 plain retest** (positive on the only
received-depth expiry, NIFTY 2026-11-17). Most later rounds were blocked or
diluted by the same three problems: too few independent dates, data that does
not exist for the claim (received depth, constituents, dated units), and new
variants of an old decision presented as new strategies.

## Lineage, good and bad

| Slots | What was good | What failed or misled | Carry forward |
|---|---|---|---|
| EN01–40 | Honest exits, earlier recording start, some large put payoffs | Fresh 2023/2026 losses; side/stop changes cut winners too; chart highs are hindsight | Keep execution repairs; no structural put advantage |
| EN41–85 | Small option-market side relationship; forward runner mechanics | Costs ate forecasts; resting-fill claims overstated, then corrected; coin-toss construction error | Causal received inputs, direct net targets |
| EN86–95 | EN87 (OI at E03's timing) improved matched E03 net in sample | Only 25 parents; 2026 negative; wrong-strike / OI clock issues | EN87 is one NIFTY hypothesis, not a universal OI veto |
| EN96–125 | Contract / hold / target changes helped specific tails | Sparse 60-date gates; duplicate OI measures; no selection support | Attribute selection, size and management separately |
| EN126–180 | Some convex books earned more than EN87 | Recent-period loss, tail dependence, more drawdown | Same-risk comparison against a fixed benchmark |
| EN181–200 | Capital / fee ledger; staged-addition leads | Thin-close management and cash-anchor defects; whole-lot adds often impossible | Fixed original-risk ledger, actual integer lots |
| EN201–245 | Strict trend stream added activity; runner mattered on some entries | Early adds enlarged winners and losers; new streams displaced parent winners; lifetime halt hid gains | Keep stream and management lineage separate |
| EN246–278 | EN275 no-chase cut trend-stream losses | Cap hurts P21; fill populations differ; two dates dominate; SENSEX loses | Limits belong to a source |
| EN279–313 | Some stall exits on doubled winners; protected floor avoided lifetime halt | Tiny changed sample; inert cushions and satellites; wallet competition | Stall is an unproven reference |
| EN314–365 | Native timing / faster stall changed a campaign; micro-cost control | Two complete native dates; trade seconds are not depth | Matched lifecycle evidence, disclose partial tails |
| EN366–420 | B stays positive in its model; label checks caught a hidden cap | Dense forecasts had no paid rank; mapping bugs; Kelly only resized two dates | Full score-path tests |
| EN421–445 | Joint contract/action study; more fundable higher-delta choices | More affordable entries still lost; gate/control repairs needed | Reprice actual instrument economics first |
| EN446–460 | SENSEX D20/D40 hypotheses; comparator repairs; fee batching | Model aliases; concentrated gains; boundary unresolved | Simplest references, explicit economic target |
| EN461–475 | Deadline repair; cleaner calibration; explicit unavailable inputs | Gate gains fragile; NIFTY candle branch exhausted | Stop that branch |
| EN476–485 | Dated lots matter (NIFTY B ordinary ₹33,593 → −₹1,473 with dated lots); planted-edge power checks work; B exit overlay +₹3,640 on B entries | Overlay did nothing for P21; sparse support blocked admission; received-depth joins and constituents unavailable | Always use dated lots; sparse support is not economic loss |
| EN486–500 | November depth recovered; intent separated from contract refusal; P21 survived fee stress and filled at both delays on one depth expiry | Separating the thesis lowered net; alternate strike routes lost; SENSEX pairs did not beat P21 | P21 original chooser stays the reference |
| EN501–515 | P21 remains strongest; positive common net under +₹5/order stress (NIFTY 109 dates, ₹4,858 ordinary) | Power test: 0/10,000 detection of a +₹250 effect at 200 expiries; NIFTY 2026 and best-date removal negative; 9 of 794 hindsight episodes matched P21 | Money tests on small samples cannot detect realistic edges |
| EN516–552 | Inactivity diagnosed (removing pullback alone opens 102 NIFTY dates); friction-scaled dip slightly positive | Literal one-tick reactive trading and timestamp-only sustained bids lost; changed-book requirement reversed apparent gains | Most slots unopened or only control-evidenced |
| EN553 | Rolling menus found more contracts and cues | Both rolling menus lost at 3s delay | Menu breadth is not edge |
| EN522–541 rerun | **EN527 plain retest** gained at both delays, both sizes and fee stresses; EN541 confirmed boundary exit helped EN524 re-entry | Single expiry only; reversal, touch and rejection lost; confirmation arm weaker | EN527 and EN541 are the two live mechanism leads |
| EN554–563 | Shared-reference retest controls; ten-second polling lowered retest median/tail (EN562) | Reclaim lagged plain retest (EN555/556/560); tighter limit bought nothing (EN557); ATM/ITM added premium not return (EN558); looser boundary still trails C0 (EN559); EN561 rests on single campaigns; EN554 money DATA_BLOCKED; EN563 SUPPORT_BLOCKED; validator verdicts pending | Plain retest remains the reference; its variants did not improve it |
| EN564–573 | First families designed for the shared engine; multi-date one-second Breeze timing/direction (151 NIFTY / 127 SENSEX dates with option presence) | Planning only; EN570 money count reopened prices on only three dates | Count gates first; no private one-date engines |

## Do not repeat without new evidence

Reopening needs dated economics, genuinely new information, or a different
action contract, and the proposal must name the nearest prior slot.

- Short-horizon aggregate-candle prediction; static order-book imbalance.
- Simple OI vetoes (EN87 is source-specific); unconditional straddles.
- Early profit taking; memory or retry of refused chases; quantity-only cost gates.
- Loosening entry gates for activity (EN03, EN67, EN421): more trades without better expectancy lose.
- Reclaim, touch, rejection, tighter-limit or looser-boundary variants of the retest (EN524, EN525, EN555–EN560) unless tested across many dates.
- Kelly or other resizing on a handful of funded dates.
- Any money verdict from one exposed expiry.

## Patterns that look new but are usually aliases

- A different threshold, window or cooldown on an existing gate: a parameter resweep.
- The same entries with a new exit: a management test, so compare on identical buys.
- A new contract choice (ATM/ITM/strike) on the same entries: an expression test, so compare at equal risk.
- More lots on the same signal: bigger exposure, not new information.
- New code reproducing an archived decision: reuse the archived result.

## Live leads and what would actually move them

1. **EN527 plain retest and EN541 confirmed-boundary exit:** test the timing
   and direction claim across the Breeze one-second dates (TRADE_BAR_PROXY,
   one lot). Make execution and size claims only on more recorded depth
   expiries (RECEIVED_DEPTH_PROXY).
2. **P21:** the strongest dated-cost lead, but fragile in NIFTY 2026 and
   without its best date. It needs prospective dates, not more variants.
3. **Data:** each new recorded expiry adds more evidence than another variant
   on November 17.
