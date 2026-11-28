# EN slot lessons: what was good, what was bad, what not to repeat

Hand-written judgment for the expiry research slots EN01–EN583, as of
2026-11-28 (EN574–EN583 are planned and unscored). The per-slot index is [EN_REGISTRY.md](EN_REGISTRY.md), generated
by `build_en_registry.py`. Planners and verifiers should read this page first,
then grep the registry for the nearest prior slots before proposing a family.
Every line here is exposed-history evidence from the cited round, not a
qualified profit claim.

## The one-paragraph history

About 580 slots were spent. The deployed pattern is still **E03.2**. The best
preserved research leads are **P21** (NIFTY OI-source entry plus expression and
adds; strongest dated-cost lead, but negative in NIFTY 2026 and after removing
the best date), **B** (archived trend reference, positive in its own model but
very sensitive to dated lot sizes) and **L / EN275 no-chase** (helps the trend
stream, hurts P21). **EN527's plain retest** gained on the only received-depth
expiry, then lost across 42 exposed NIFTY expiries on one-second trade bars
(EN565). On those dates the retest direction more often reverted, which is the
basis of the unscored EN576 counter-day probe fade. Most later rounds were
blocked or diluted by the same three problems: too few independent dates, data
that does not exist for the claim (received depth, constituents, dated units),
and new variants of an old decision presented as new strategies. EN574–583
found that many "missing" dates existed and the source could not read them.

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
| EN564–573 | Shared engine across 42 NIFTY dates; per-intent deadline; independent checks caught a sale-fee reserve and two support-gate errors; the registered 480s index move at every cue was the most useful output | Every broad-date continuation lost (retest −₹16,675 / −₹13,491, first break, rolling, directional change, morning, midday, all-day); stall exits hurt identical buys; the opposite arm's gain was concentrated; EN570 only three dates; SENSEX unsupported | Report registered diagnostics, not only money. A required 1s index silently dropped 104 NIFTY 2024–25 expiries |
| EN574–583 | **Planned, unscored** (two Claude review rounds, all pilots). Parity underlying U=K+CE−PE unlocks the 2024–25 expiries; counter-day failed-probe fade S1; T1 / sealed C1 halves; necessity nulls | S1 is mined from the 42 2026 dates; on them it also beat a same-size-pullback control and was not a boundary-second artifact | Direction before money; one sealed confirmation; never open C1 except through EN583, at most once |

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
- Afternoon continuation at 1s range breaks on expiry (retest, first break,
  rolling range, directional change, all-day window): EN564–573 lost on 42
  dates, and the index continued only 43.7% after the return. Reopen only if
  EN575's unconditional continuation share revives it.
- Buying a with-trend pullback and reclaim after a parent signal (EN89, EN249,
  EN283) failed. EN576 differs only by requiring a failed counter-day probe and
  beating a same-size-pullback control.

## Method pitfalls found by EN574–EN583 planning

- A money null sampled on the :01 minute grid overpays at entry (next print
  +0.170 ₹/unit at :01 against +0.009 over every second on 2026 NIFTY). Sample
  random-entry nulls from every second, and enter clock-based arms past :06.
- A next-print minus decision-close gap mixes an elevated decision print with a
  real fill edge. Use it as a reported label, not a pass/fail correction.
- Check the minute-stamp convention before any minute bar carries an outcome.
  On 2026 NIFTY index, [s, s+60) matched 15,720/15,720 minutes. Option 1m closes
  agree with 1s only 77% within a tick, so gates must allow for that.

## Patterns that look new but are usually aliases

- A different threshold, window or cooldown on an existing gate: a parameter resweep.
- The same entries with a new exit: a management test, so compare on identical buys.
- A new contract choice (ATM/ITM/strike) on the same entries: an expression test, so compare at equal risk.
- More lots on the same signal: bigger exposure, not new information.
- New code reproducing an archived decision: reuse the archived result.

## Live leads and what would actually move them

1. **EN576 counter-day probe fade (unscored):** EN575 must first transfer the
   direction sign on the 52 rule-unseen 2024–25 NIFTY dates. Only then price
   it, and only EN583 may open the sealed 52, once.
2. **EN527 plain retest and EN541 confirmed-boundary exit:** the broad-date 1s
   retest lost (EN565). The received-depth claim still rests on one expiry and
   needs more recorded depth expiries (RECEIVED_DEPTH_PROXY).
3. **P21:** the strongest dated-cost lead, but fragile in NIFTY 2026 and
   without its best date. It needs prospective dates, not more variants.
4. **Data:** each new recorded expiry adds more evidence than another variant
   on November 17. Check whether a source can read a date before calling that
   date missing.
