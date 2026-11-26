# EVAL36: frozen metrics, comparisons and verdicts (fixed before the score)

Implements PROTOCOL36's evidence ladder on the round-36 ledgers. Everything here is computed by `evaluate36.py` from `ledger-index36.json`, `stress-index36.json`, the frozen labels and forecasts, and `diagnostics36.json`. No threshold below may be changed after the score.

## Inputs and units

- One ledger per (case, lane, index, controller).
- `days[scenario]` holds the independent fresh-30,000 sessions. `wallet[scenario]` is the one chronological continuous wallet (`P`, `liq_dd`, `halted`, `first_halt`, `days[].result.net`).
- All money is in rupees after fees.
- Scenarios: ordinary, adverse, catastrophe.
- The common calendar is each index's dates from its 41st date on: NIFTY 157, SENSEX 23. Native sessions are separate cohorts: NIFTY core (2 dates), NIFTY_PARTIAL, SENSEX.

## Per book (case × lane × index × controller)

**Totals and drawdown.**
- Independent net by scenario.
- Continuous net `wallet[sc].P` and continuous marked drawdown `liq_dd`.
- Halts and first halt.

**Activity.**
- Funded dates and campaigns.
- Gross, fees and net from bank events.
- Win/loss counts, unresolved count.

**Concentration.**
- Independent net with the best 1, 2 and 5 dates removed (ordinary and adverse).

**By year.** Independent and continuous net per calendar year. A year with fewer than 10 funded-union dates, where the union is over the case and its comparator, is INCONCLUSIVE.

**Delay and stress.**
- Primary-ledger arms: `entry_plus1`, `sell_plus1`, `initial_plus1` and `add_plus1` on the minute lane; `arrival_{1,3,10,60}` on the native lane. Each is the sum of independent adverse nets.
- Every stress arm in `stress-index36.json`: independent ordinary and adverse net, and continuous ordinary net.

## Paired comparison (case vs its frozen comparator, `families36.Case.comparator`)

**Calendar.** The same lane, index, controller and calendar. If the comparator is a FULL-calendar reference and the case is COMMON, use the comparator's `CAL36:` re-score.

**Day differences.** Day-by-day difference `Δ_d = case_d − comparator_d` (independent sessions) for ordinary and adverse.

**Attribution (every changed date).** For each date where the campaign sets differ:
- new positive dates and new losing dates;
- saved losers (comparator lost, case flat or better) and removed winners;
- changed contracts, prices and size;
- changed exits (the same entries with different exit reasons);
- capital availability (a comparator campaign was blocked in the case by budget or capacity).

Component keys are source + side + role. Realized net minus unresolved premium debit must sum back to each day.

**Bootstrap.** Complete-date paired bootstrap: 5,000 resamples of dates, seed 366380, giving a 90% interval for the mean `Δ` and for the total `Δ`.

**Independent changed dates.** The number of dates with `Δ ≠ 0`. Fewer than 20 makes superiority INCONCLUSIVE.

**Power.**
- Using the empirical standard deviation of the per-date `Δ` and the number of calendar dates, report the detectable mean improvement at a two-sided 10% level with 80% power, plus the power to detect +₹100 per expiry.
- For drawdown, report the observed ratio and whether a 25% reduction lies inside a block-bootstrap range of the comparator's `liq_dd` (5,000 resamples of 4-date blocks, seed 366380).

## Family-maximum multiple comparison

Across every CELL case row of EN367–EN371 and EN373–EN380 that has a NIFTY minute PRIMARY book (contexts count as separate rows, so there are more rows than the 70 monetary settings; ordinary fills):
- the statistic is each cell's mean `Δ` vs its comparator;
- the null is a date-level sign flip of every cell's `Δ` jointly (2,000 draws, seed 366380);
- the family-max p for a cell is the share of draws whose maximum over all cells is at least that cell's statistic.

**Calibration before any inferential reading.** Before the p-values are read as inferential, apply the identical procedure to 200 synthetic panels: clustered, skewed (lognormal-mixture) per-date `Δ` with true mean 0 and the same number of dates and cells. If the empirical false-alarm rate at p ≤ 0.10 exceeds 0.15, every p-value is labelled DESCRIPTIVE. Formal significance is false for this wave in any case, because the history is exposed.

## Forecast scores (model families EN367–EN371, EN369 tail, EN373)

On the common calendar, for each test date, using that date's pooled actions:
- **Multinomial models:** Brier score and log loss vs the Dirichlet-one base rate of the same fit block.
- **EN367:** index-move RMSE vs zero and vs the unconditional mean, in σ units.
- **Ranking:** the realized adverse net of the predeclared top-ranked group (each date's predicted top quintile), averaged over dates, under ordinary and adverse labels.
- **EN369:** how often a realized tail action was in its date's top quintile before the move, and the false-alarm loss (realized net of top-quintile non-tail actions).

## Verdicts (per case, NIFTY minute PRIMARY unless stated; SENSEX and native reported alongside)

1. **MECHANICS_VALID:** `verify36` and `test36` PASS for the case's family.
2. **FORECAST_USEFUL** (model families only): proper score better than the base rate on at least 60% of dates, and positive top-quintile realized net under both ordinary and adverse labels.
3. **DEVELOPMENT_LEAD:** all of:
   - positive continuous net in both ordinary and adverse;
   - paired total `Δ` > 0 in both;
   - continuous `liq_dd` ≤ max(1.25 × comparator, 500);
   - independent net excluding the best two dates > 0;
   - no supported (≥ 10 funded-union dates) losing year, and no year deteriorating by more than max(500, 10% of the comparator's absolute yearly net);
   - not rescued by halts: the LEGACY and PRIMARY continuous nets have the same sign;
   - at least 20 independent changed dates; otherwise report INCONCLUSIVE.
4. **PROSPECTIVE_EVIDENCE:** never awarded here.

**Special labels.**
- **TAIL_RESEARCH_ONLY:** positive, but removing the best date makes it ≤ 0.
- **EXECUTION_DEPENDENT:** better than the comparator only under ordinary fills.
- **BLOCKED_NO_VALIDATED_FORECAST:** V0-sourced and no admitted action.
- **ALIAS:** identical day nets to another case.
- **INERT:** no changed date vs the comparator.
- **NOT_ADAPTED:** the required head was not READY.

**Round-35 screen.** Also report the inherited round-35 screen next to the verdict (INERT / DEVELOPMENT_LEAD / RISK_TRADEOFF / NOT_BETTER from round 29/35's evaluator logic: better total and same-or-better drawdown → DEVELOPMENT_LEAD; better total with worse drawdown → RISK_TRADEOFF; otherwise NOT_BETTER).

## Resolved implementation choices (fixed before the score)

The evaluator records its 16 resolved ambiguities in `evaluation36.json` → `meta.ambiguities`. All are accepted. The main ones:
- DEVELOPMENT_LEAD requires MECHANICS_VALID.
- CONTROL rows are never leads.
- The 20-changed-dates rule uses min(ordinary, adverse).
- Not-rescued-by-halts means the LEGACY and PRIMARY continuous nets have the same sign.
- Capital availability is a proxy from overlapping campaigns and budget.
- Power uses the normal approximation.
- The proper score is Brier/log loss where class probabilities are stored (V0), otherwise squared error against the base prediction.

## Outputs

- `evaluation36.json`: every case, book, comparison, attribution, score and verdict.
- Reports via `report36.py`: RESULTS36, YEAR36, ANATOMY36, COMPONENTS36, TRADE_CASE36, FORECAST36 and COVERAGE36. Every cell, failure, alias and missing date appears; there is no single winning-cell table.
