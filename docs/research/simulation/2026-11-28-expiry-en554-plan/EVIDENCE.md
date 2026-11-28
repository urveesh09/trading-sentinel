# Checked evidence, limits and source research

2026-11-28; family-planner review. This is not an independently implemented
reconstruction of every historical study.

## Latest delivery

Read accepted [REPORT](../2026-11-28-expiry-en553/REPORT.md),
[RULES](../2026-11-28-expiry-en553/RULES.md),
[EN527](../2026-11-28-expiry-en553/EN527.md),
[EN541](../2026-11-28-expiry-en553/EN541.md), CHECKPOINT, sources49.py,
book49.py, compare49.py, witness49.py, study49.py and deliver49.py. Read
quotes46.py in the preceding EN516 study for actual timestamp/lot support.
Lineage is in INHERITANCE and the EN476-plan LINEAGE43 map. These maps are
navigation, not verification of every former experiment.

Re-ran using C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe, Python3.11,
OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, -B -W error::RuntimeWarning:

- `deliver49.py verify`: ten family commits and 5,664 order rows verified.
- `-m unittest test49`: six tests pass, 2.878 seconds.

The prior 95-test suite is part of the accepted delivery, not re-run here.
Financial checks do not establish real broker fees, queue fills or future edge.
No new price outcome, activation sweep or market simulation was run here.

## Actual lessons

- EN527 plain retest: six campaigns per arrival scenario, one date. One lot
  earned 1,961.45 / 1,968.08; full size 11,023.39 / 9,607.01. Plus5/order
  remained positive. Removing largest campaign leaves 5,586.46 / 4,904.70,
  but removing the only independent date leaves no sample.
- Three same-episode/same-size joins show cheaper retest entries. Changed
  admission, capacity and cooldown also change the trade population.
- In sources49.structural the plain retest occurs when signed index distance
  from the old boundary first becomes nonpositive. No reclaim is required.
  Calling it proof of a held boundary or second push is inaccurate. This is
  a semantic distinction, not a newly alleged ledger/cash defect.
- EN541's confirmation helped EN524 re-entry and hurt EN527. It compares two
  distinct underlying states and sellable deterioration; it is not a magic
  universal exit. The retest invalidation level is the observed return price,
  different from the original broken boundary.
- EN553 rolling menus produced more cues but no base-fee funded improvement.
  EN525 range rejection lost gross; midpoint exit worsened it. Do not reopen
  these as if the new retest result proved all range trading works.
- Spread-aware exit, noise trail and sliced exit controls were observed
  aliases. They do not justify more threshold grids on the same purchases.

## Primary external research consulted

- [Passerini and Vazquez, Optimal Trading with Alpha Predictors](https://arxiv.org/abs/1501.03756):
  costs, impact and predictor persistence jointly affect whether and how to
  trade. Motivation for comparing entry mechanisms with actual costs, not
  evidence that a retest forecasts an Indian expiry option.
- [Leung and Li, Optimal Mean Reversion Trading with Transaction Costs and Stop-Loss Exit](https://arxiv.org/abs/1411.5062):
  entry and exit depend jointly on modeled costs/stop constraints. Their OU
  spread assumptions are not imported into NIFTY or used to justify parameters.
- [Kite order API](https://kite.trade/docs/connect/v3/orders/): distinguishes
  submitted orders, statuses, quantities and actual trades. Relay delays in
  our Q study are hypothetical arrival scenarios, not measured broker latency.
- [Zerodha stop-loss documentation](https://support.zerodha.com/category/trading-and-markets/charts-and-orders/order/articles/what-are-stop-loss-orders-and-how-to-use-them):
  a triggered limit can remain unfilled. No plan below funds additional risk
  from a hoped-for stop price or guarantees a no-loss session.

These sources motivate test design only. No imported Sharpe, parameter,
historical market rule or exchange calendar is assumed without local evidence.
