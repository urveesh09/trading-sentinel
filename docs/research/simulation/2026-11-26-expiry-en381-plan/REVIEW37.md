# What round 36 established, and why the search has stalled

## Independent work performed for this review

`audit37.py` imports no trading module and makes no network call. At reviewed Dev HEAD `50de1d2a`, it checked SHA-256 identity for:
- 20 source files bound to the executable freeze;
- 3 pre-score receipts;
- 402 frozen local dataset/forecast/label/held-state inputs;
- all 1,221 main and 4,896 stress ledger files.

There were no missing files or hash mismatches. It separately summed the persisted B and L day results, checked each selected day against bank cash minus opening, and checked their continuous-wallet P against the wallet's own day-result sum. This is a **bounded identity/arithmetic review**, not a new independent reconstruction of every trade, fee, forecast or official contract.

The existing 18 mechanics tests are rerun without `--receipt`; their output is saved here so the old receipt is not overwritten. The mechanics rerun result is recorded in validation37.json after completion. The developer's 351,780 label-cell reconstruction, 65 parity books and archive restore remain inherited evidence: their receipts and hashes were read, not those whole jobs rerun in this turn.

## Numbers reconciled directly

Common-calendar NIFTY, 157 dates; own 30,000 wallet; PRIMARY controller; rupees after modeled fees:

| Book | Ordinary net | Adverse net | 2026 ordinary | 2026 adverse |
|---|---:|---:|---:|---:|
| B | 37,688.94 | 41,108.13 | 9,421.27 | 10,759.20 |
| L | 31,223.57 | 35,046.46 | 1,994.49 | 4,351.91 |

These are exposed-history research books using declared proxies, not broker profits or qualified forecasts. Nevertheless, saying the current research cannot make more than 2,000 in 2026 confuses L with B. New entries must add to B or improve a clearly named risk/activity trade-off.

The 2026 figures cover the dataset's studied 2026 sessions, not a completed calendar year or all expiries through today's date. None is a forward annual-return forecast.

## Concrete correctness limitations

1. **EN376 support is checked too late.** `hooks36.plug_runner` calculates rounded runner size and can return CHECK_SELL36 before asking whether its model is READY. For 2–3 lots and a 25% remainder it sells all. That contradicts the documented no-adaptation fallback. This is a real policy implementation discrepancy, not just a wording issue.
2. **EN376–EN378 ~V0 have the wrong inherited policy for the intended comparison.** `sources36.planmap` only attaches `policy36` if a `policy` key exists. Those settings omit it and therefore use LEASE management on V0-selected entries. Matched comparisons within that actual policy can remain arithmetic-valid; they do not test the intended V0-policy enhancement. Mark intended-policy claims UNTESTED rather than treating these as clean failures of those hypotheses.
3. **The checker does not fully verify model-driven exits.** `verification36b.json` explicitly counts 302 BANK36 value-leg decisions as not checked. VERIFICATION36.md additionally describes 154 checkpoint-head omissions, but the JSON has 154 `rule_CHECK_SELL36_ok` checks and **no nonzero model-leg-omission counter for them**. The source has an omission path; the recorded count does not establish 154 unverified model decisions. The documentation should distinguish mechanical checkpoint checks from genuinely triggered, unsupported model legs. This review corrects the earlier commentary's overly broad checkpoint count.
4. **Held-state learning is a domain-transfer experiment.** `heldstate36.states_of` derives reachable states from V0 policies and their exits. The same continuation head is applied to B positions, whose entry/lease distribution differs. Its two-minute target also does not establish the optimal value of B's longer lease. A losing value exit is not evidence that all conditional exits are unknowable.
5. **One-lot action labels do not automatically define multi-lot policy payoffs.** The book sizes actual whole lots and recalculates net/R, while fixed order costs do not scale linearly. This is disclosed architecture, not a proved financial arithmetic bug. Future experiments must label/reprice the actual action quantity and policy when they use value for sizing.
6. **The reported p-value calibration is loose.** The frozen test targeted p<=0.10 and tolerated false alarms up to 0.15; the observed rate was about 0.115. That is not a demonstrated 5% false-alarm procedure. The code already says formal significance is false on exposed history. Do not upgrade these descriptive results to statistical qualification.

Do not overwrite or quietly rescore the old round. A new, separately named repair lane must reproduce actual old behavior first, then test intended behavior. If a correction changes returns, publish both and explain the affected families.

## Why so many generations did not produce a robust successor

**Many experiments were dependent.** They reused the same few hundred expiry afternoons, often the same 20–40 campaigns and the same large winner. Hundreds of variations do not supply hundreds of independent confirmations. A pre-score freeze prevents intrarun tuning; it does not make already-studied dates unseen again.

**Most new activity bought small noisy moves.** On the reported EC2 two-minute opportunity set, 1,047 fills lost about 63,000 with 51,600 fees. Recent velocity predicted continuation where realized net was negative. Repeated cheap-option round trips can therefore add activity and reduce profit. A 30,000 wallet is not automatically deployed, and a permitted 10,000 loss does not create positive expectancy.

**Direction is only one part of the payoff.** The forecast must predict a move large enough, early enough and persistent enough for a particular contract at an achievable price. Correct index direction can coincide with an option losing time value or being bought after repricing. An observable price change has causes, but those causes need not be observed before competitors price them.

**The latest learners mostly addressed the same feature/target limitation.** Linear two-stage returns, five-outcome classification, cross-strike residuals and a short-shock state model did not rank positive after-cost trades. That is useful negative evidence for these implementations on these tapes. It is not proof that all nonlinear relationships, longer horizons, basket leadership, news or observed order-flow transitions lack information.

**Management was asked to repair bad admissions.** Faster stops cut recoveries; early profit taking destroyed the rare large winners; checkpoint heads lacked independent states. B's existing longer lease and selective entries remain valuable controls. Retain their economic behavior until a matched alternative earns its replacement.

**There are only two core native dates in this round.** Millions of one-second rows still represent two market paths, and one-second trade bars are not a reconstructable exchange queue. EN372 only measures event feasibility on those dates. It cannot conclude generally that execution is not a bottleneck; the reported minute-delay stresses show substantial execution sensitivity elsewhere.

**The old permanent drawdown halt mixes strategy and funding.** An unhalted independent-session winner may never be available to a continuous account. Conversely, a fixed small halt may prevent later recovery. Report both controller effects without forgiving losses or replenishing the account.

## What is worth retaining

- B's trend source and lease as the primary economic reference; L's no-chase behavior as a separate selective source.
- Large winners: report tail capture and the cost of cutting them, rather than assuming a small target is safer in expectation.
- Early paid additions as a conditional capital mechanism, with matched initial-size controls; never call increased stake a new prediction.
- Stall exits after a winner has made progress, but only on enough independent campaigns and with correct policy-specific states.
- Quote freshness, immutable source/contract/price limits, honest pending exits, whole lots, fee reserves and separate unresolved valuations.
- Independent raw-rule verification and preserved failures. Those controls caught real defects.

## Change in research objective

Stop optimizing “number of profitable-looking backtests.” Measure **new profitable dates captured, incremental after-cost profit at matched risk, robustness to achievable latency, and continuous capital survival**. A useful successor may be B plus one complementary source. It need not replace a sound entry and exit mechanism merely to have a new EN number.

There is no evidence here for a promise of profit on every expiry, 100% annual wallet return, or a loss-free controller. The thirty-family plan seeks a better trade-off; prospective performance remains an empirical question.
