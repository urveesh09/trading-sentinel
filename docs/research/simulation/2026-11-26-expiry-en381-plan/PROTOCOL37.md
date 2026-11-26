# Execution protocol and acceptance for the developer

## A. Five bounded work phases

**P0: repair, identity and evidence inventory.** Read REVIEW37 and reproduce the actual old references. Correct intended-policy semantics in a new separately named lane. List existing Dev evidence by index/date/window/interval/contract identity/quote versus trade bars/receipt clocks/OI age. Do not assume yesterday's download has been imported, and do not inspect all drive contents or initiate downloads. Hash the permitted source manifests. Publish which families are runnable, duplicates, inert, missing input or unsupported before monetary scoring.

Break NO_AFFORDABLE_CONTRACT into absent recorded strikes, no contract in the inherited premium band, full-premium cap, no whole lot/capacity, and stale/missing quote. These are different constraints. A larger wallet cannot repair an unrecorded strike, and a hidden premium-band restriction must not be described as insufficient cash.

**P1/P2: entry-source challenge.** Implement EN381–400's finite sources. Counts first: events, overlaps, nonfills, unavailable contracts and affected dates. Compare old families' event IDs and effective rules to catch renaming. Score feasible sources at fixed one-lot and 2,500-cap quantities with their explicit policies. Each source gets its registered raw economic outcome before any model, risk budget or multi-source profit can mask it. Publish losing sources too.

**P3: conditional inference and management.** EN401–406 use only ready domains. Freeze feature blocks, model capacity, exact targets and all control policies. A source failing net economics can still produce a registered diagnostic ablation, but it does not automatically receive sizing, an integrated book or extra parameter search. State unsupported heads explicitly. Do not spend on thousands of identical empty ledgers.

**P4/P5: capital and one account.** EN407–410 run on fixed B/L controls and earlier-date eligible sources. No full-panel “best” source or management variant is inserted. Separate signal gains, fee amortization, leverage, controller changes and true complementarity. End the round with every family's verdict and the evidence for opening any of the reserved ten slots.

These phases are operational gates, not permission for within-round profit-directed rewrites. Implement and Git-freeze the complete executable registry first. A source's failure may prevent a dependent book by its already-registered gate; record its status. Opening reserved research means a new plan, new freeze and another disclosed exposure, not tuning the failed cell until it passes.

Whole-panel screening verdicts may prioritize later research, but **cannot determine eligibility inside an earlier historical portfolio day**. EN407–410 use only information available before that day, including source economics. EN410's prior-only selector retains all feasible registered sources in its historical candidate universe, even if their final whole-panel result later fails. Otherwise the phase gate itself would leak future performance into the ledger.

## B. Tests that must run before money

1. Effective-policy snapshot for **every cell, control, source context, index, fill arm and controller**. The snapshot must contain explicit entry and exit policy keys. No missing-key defaulting, unknown enum or source-tag mismatch.
2. Actual scoring worker and actual report/serialization path for every distinct case kind; one deterministic funded fixture, one nonfill and one unresolved fixture. Counts-only smoke output. Do not merely call an inner pure function.
3. Property/counterexample cases for support-before-rounding, one/two/three lots, partial fills under one order ID, separate sell orders, caps at 2,500/5,000, absent bids, target/stop ties, 15:14 cutoff, past-close cleanup, token-independent offline replay and put/call sign symmetry.
4. Chronology tests perturb all future observations, future model labels, today's normalizer rows and future dated weights. Every earlier decision, feature, source universe, model and cap must remain unchanged. Check the whole source path, not just a feature helper.
5. Restarts serialize model vintage, source episode, consumed day risk, pending order IDs/remaining quantities, used displayed liquidity and next review deadline. Interrupted and uninterrupted funding/events must agree. Service opportunities are elapsed-time due checks; exact-second equality may not silently skip reviews.
6. Quantity/fees: compare the raw tariff calculator and engine arithmetic on independent order fixtures. Net/R changes with fixed fees and number of lots. When cash trims quantity, rewalk actual depth and reprice fees. A label and funded action must share quantity or carry a demonstrated exact transformation.
7. Old-reference parity with hooks installed and disabled. Test context cleanup after exception. No edits to immutable ancestor engines, no claimed runtime defect from an isolated research adapter alone.

An independent verifier should be written from the frozen written contracts. If separate agents are explicitly authorized, use that independence; otherwise a second implementation must not call the decision functions it purports to check. Testing engine labels against the same engine proves consistency, not the absence of shared timing or tariff assumptions.

## C. Score only once, preserve revisions

Create a new run folder `2026-11-26-expiry-en381` or a date-correct new folder. Freeze source hashes, effective registry, data manifests, environment, packages, proposal, parent identities and all named controls in Git before reading money. The proposal here is not that executable freeze.

Offline runner, no scheduler, broker/order API, Telegram, runtime writes or secrets. Reuse sealed permissible inputs, network-disabled imports and a single immutable process configuration. Do not edit code while hash-guarded jobs run. Use the isolated scientific environment. Keep scoring and resource-heavy verification/stress sequential when necessary to respect memory guards.

On a crash retain the attempt, logs and atomic completed files. If it is a defect, add the missing real-path test, document the semantic impact, create a new executable freeze and only then complete the remaining score under a new version. Never claim “no money was seen” if a smoke test printed profit. A defect discovered after results remains a disclosed correction lane; matched old numbers are preserved.

## D. Economic reports and decision rules

For every viable cell show independent-session **and** continuous-wallet gross, costs, net, swept profit, marked drawdown, losing-date rate, expected shortfall of the worst 10% of expiry dates, longest loss/no-trade run, funded dates, wins, nonfills, unknowns, unresolved exposure and controller halts. No-trade dates are zero returns; unavailable dates are separate, not fabricated zeros.

For each paired contrast show:
- new positive and new losing dates;
- saved losers and removed winners;
- same trade at changed price/size/exit;
- capacity/funding/slot collisions;
- ordinary/adverse whole-path results and common-filled constant-quantity results;
- best 1/2/5 dates removed and the fraction of gain supplied by the largest dates;
- each year, rolling 20-expiry blocks and the reported 2026 calendar;
- source ready→decision→request→fill→sale timing and entry price relative to the sealed cap.

Also produce an opportunity-gap report on a fixed, predeclared 3-minute clock and the actual affordable contract pool: hindsight net-positive opportunities after real costs, their maximum attainable marked scale under the stated fill proxy, and whether each source recognized them before repricing. This is a **nontradable hindsight bound**, not a prediction or an achievable profit target. Attribute missed opportunities to missing evidence, unaffordable contracts, absent source signal, rejected price, cash/slots, or management. Never feed future opportunity labels back into that day's eligible universe. This distinguishes “the day had a large swing” from “our source could know and fund it.”

**Source gate:** a raw source qualifies for deeper capital work only if after-cost net is positive under both fill models, or positive gross under both with a clearly quantified fixed-fee shortfall eligible for EN407. Rankers additionally need positive predicted-top-group net under both and calibration on previously unseen-in-that-fit dates. No future day's top quintile is used as an executable order selector.

**Better trade-off, not one overloaded verdict:**
- `MECHANICS_VALID`: all actual-path tests, identities, timing/decision checks and independent reconstructions pass; explicitly list unchecked dimensions.
- `ENTRY_ECONOMICS_FAIL`: no positive after-cost source/ranking evidence. A good Brier score cannot override this.
- `DEVELOPMENT_COMPLEMENT`: positive incremental continuous net versus B under both fills, positive standalone source net, no extra top-up/halt forgiveness, and marked drawdown <=1.25 times the matched B reference. Fewer than 20 independent changed dates is SUPPORT_INCONCLUSIVE even if the point estimate is good.
- `DEVELOPMENT_RISK_ALTERNATIVE`: positive net in both fills, materially reduced drawdown (at least 25%) at matched average premium spend; report profit sacrificed. This is a different objective, not a larger-profit successor.
- `TAIL_RESEARCH_ONLY`: positive net but concentrated in very few events or negative after removing the best two dates. It may be a deliberate convex payoff source; do not call it steady income.
- `PROSPECTIVE_QUALIFIED`: **not awarded by this round**. Requires a separately registered future sample, chosen evidence goal and risk limits.

Supported years and rolling blocks are reported, not erased. A losing year is not by itself an arithmetic defect or proof of zero expectancy. Any deterioration must be visible. Similarly, do not force every year positive and then mistake the resulting tuning for consistency. Put point estimates and uncertainty beside each other.

At most two complementary economic hypotheses and one risk alternative may be nominated for prospective measurement. An identical B book is NO_NEW_SOURCE, not a promoted successor. If none qualify, stop and identify whether the blocked asset is evidence, forecasting information or executable economics; do not promise that EN411–420 will manufacture an edge.

## E. Statistical safeguards

All prior dates, including previously called holdouts, remain exposed. Use strictly chronological cross-fitting for development comparisons. Split entire dates, group overlapping actions, cluster uncertainties by expiry date, preserve cross-family dependence and show parameter neighborhoods instead of only the maximum cell. Do not pool NIFTY/SENSEX unless a registered transfer arm separately succeeds; their liquidity, costs and contracts differ.

Calibrate an inferential procedure before using it: at least 1,000 synthetic null panels with skew, date clustering, common family shocks, no trade, rare jackpots and selection. Target familywise 5%, and report its binomial interval; if its 95% upper bound exceeds 7.5%, label p-values descriptive and do not use them as a qualification gate. A mean-zero asymmetric null cannot automatically use symmetric sign flips. This does not repair accumulated human selection; formal fresh-history significance remains unavailable here.

Report power at +100 net rupees per expiry and a 25% drawdown reduction. Also report how many independent changed dates the proposed effect needs. Do not impose ten trades in each 60-date window and then call dozens of fallback aliases meaningful model trials. Low support means low support, not automatic failure or success.

## F. Stress and resource discipline

Minimum M stress: later entry by one observed minute, later exit by one, delayed initial versus add separately, doubled synthetic spread, 5% participation and all-open-premium-zero. Q stress: 1/3/10-second additional arrival, 5/15-second review cadence with at least two offsets, missing/degraded quotes and no fill until a later real packet. Apply depth consumption across simultaneous campaigns. Report genuine gaps; no perfect price interpolation.

Run full financial stress on all source cells and potential economic leads; downstream blocked aliases can share exact hash-identical results with a visible reuse index. Preserve a manifest row for every registered case. No negative economic cell disappears merely because full integration was gated.

Storage: one content-addressed, compressed action-label cache keyed by complete data/contract/quantity/policy/fill vintage; one manifest for referenced ancestor files, no copied ancestor archives. Stream financial checks and reports. At phase 0 estimate new bytes and current free space. Reserve at least 10 GB and stop cleanly at a declared per-run 2 GB new-output ceiling until a storage plan exists. Do not delete existing data, old failures or the recorder to make room. Raw quote bodies remain one sealed copy; comparison cells reference them.

New rule branches need meaningful tests, but do not rerun a 6,000-test runtime suite for documentation alone. Any future shared/runtime source change separately requires its applicable suite and promotion workflow. This proposal has no such runtime change.

## G. Deliverables and stopping

Required files: effective-policy registry, phase-0 inventory/alias/support table, executable freeze, commands/exit codes, all-cell results, YEAR, ANATOMY, COMPONENTS, TRADE_CASE, FORECAST, COVERAGE, VERIFICATION, STRESS, source/label/ledger indexes, archive restore receipt, LESSONS and INHERITANCE. A component ledger must reconcile fees and P&L to the account, not merely describe a good trade.

Explicitly mark intended-policy repairs, changed assumptions, unverified official identity, missing market data and checker omissions. Independent model-value and admission checks cannot be waived by a bank-balance reconciliation. Preserve failed verifier runs; corrections to a verifier do not automatically exonerate the engine without raw examples.

Update SYSTEM_GUIDE, NEXT_AGENT_PLAN, HANDOVER_CHECKLIST and EXPIRY_RESEARCH_EN with each implementation commit, preserving other work. Regenerate the atlas if runtime declarations change. Verify documentation immediately after every commit. No push/deploy, live paper addition or capital change follows from a research result without its normal authorized workflow.
