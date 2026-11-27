# What the latest result really means

## Review scope

I reran `deliver43.py verify` successfully: ten family commits, forty recorded
contrasts and 52 committed file hashes. The full 41-test mechanics collection
passed, including 19,515 reconstructed capital transitions over 1,200 seeded
histories. The four new test modules alone contain fourteen tests; forty-one
includes the inherited twenty-seven. Do not inflate either count.

[review44.json](review44.json) independently reopens the forty archive members,
checks their hashes and traverses 5,950 order cash steps and 17,556 day cash
identities. The original auditor's 8,118 count additionally includes fixed-order
repricing/control structures; these counts are not directly comparable. This
review did not reconstruct every market signal or independently refit every
synthetic panel. Cash correctness and source correctness are different claims.

## Concrete coverage defect: two genuine CSV schemas

`native43.inspect` requires the field `option`. Of 114 existing native CSVs,
110 instead use `opt`, while also providing an explicit `underlying`. They
were rejected before checking their prices. The four older files use `option`
and infer the index from the filename. Neither schema should silently substitute
for the other; both are directly observable and can be normalized explicitly.

I reopened the same hashed files, checked 502,920 rows across 110 index/date
pairs, normalized only these declared identity fields, and applied the old
matching conditions unchanged. The result is twenty positive-volume matches
among 254 archived order observations, not zero. These collapse to eight
distinct contract/action/intent clocks on 2025-11-13, 2026-02-10 and 2026-07-21.
[Matched observations](native-matches44.json).

This is an actual feasibility-adapter omission. It does not make the old
financial simulations profitable, prove whole trade tails exist, prove share
volume units, or turn ten-second OHLC into received depth. Strictly later fill
availability and intrabar ambiguity need their own check. The preserved old
zero-match report remains reproducible under its narrower parser.

## Test-scope limitation: old orders versus new dates

The received archives cover November 16/17, 2026; the 197-date minute panel ends
earlier. Zero old-reference-date overlap is therefore unsurprising. It blocks
validation of those exact old fills, but it does not prove that the frozen
strategy cannot be recomputed from market inputs on November 17. Exact source
feasibility depends on dated instrument metadata, required warmup, feature
fields, complete option universe, observation times and exit tail.

EN487 asks that broader question. It must recompute source decisions, not replay
the old positions or insert a famous historical winning clock. If necessary
inputs are missing it reports the missing field/window. Sampled quote-derived
bars must not be mislabeled as exchange trade OHLC or exact archived-source
parity. The recorded day is already studied and is not a new untouched holdout.

## Dated lots changed the parent ranking

These are the retained FULL_LOT_DATES / PRIMARY proxy summaries, in rupees:

| Source | Ordinary | Adverse | 2026 ordinary / adverse |
|---|---:|---:|---:|
| B | -1,473.28 | +8,885.13 | +3,893.52 / +11,177.15 |
| L | +27,351.29 | +32,748.58 | +2,383.21 / +4,769.86 |
| P21 | +54,045.50 | +52,368.00 | -6,102.22 / -5,319.00 |

P21 is not qualified: remove its best five dates and its net turns negative
under both fills. L ordinary is negative without its best date. B ordinary
is already negative. Historical broker fees and minute volume units are still
unverified; the dated charge lane is a proxy on a shorter common calendar.
These are hypotheses to preserve, not cash we can claim the broker would pay.

B's normalized-to-dated ordinary loss of 35,066.75 is not a simple share multiplier.
Its source dates fell from 37 to 27, its funded dates from 25 to 21, and cash,
fees and opportunity scheduling changed. Fixed old-order lot substitution stays
positive at 29,550.34, showing why rescaling an old ledger is not a regenerated
strategy. The normalized bridge itself is 33,593.47 rather than the old archive's
36,885.32; liquidation/FIFO changes must remain explicit separate comparisons.

The source and economic expression are coupled. `economics43.source_map` calls
the reference path, which delegates through multiple earlier source versions.
The outer `cap=2500` argument is not a universal source setting: the REFERENCE
branch in sources34 delegates to old_map without forwarding that argument.
Changing that caller to 10,000 would not prove all source caps were updated.
This is a contract/provenance issue to expose, not a claim that the developer
ignored the wallet mandate or that simply enlarging caps will win.

## The synthetic study has two different questions

EN477 fits a selector and imposes a thirty-supported-date training requirement.
At the B funding mask it has no supported fit window. That arm cannot detect
even a planted edge because it never gets to fit. It is not evidence that a
fitted forecast attempted and failed to recognize the synthetic predictor.

EN479 supplies the direction as an already known cue and asks whether a sparse
fixed source can be screened. Its moderate NIFTY B/L effects were detected in
1,000/1,000 panels. Its rare-tail effects still had little power. Thus 'nothing
can be detected at our cadence' is too broad. Observing a source, having labels,
fitting a selector and funding a trade require distinct masks.

Dense null false positives of 4.8% and 5.2% with intervals spanning 5% are
compatible with finite-simulation noise near the nominal rate. They do not prove
the pipeline is broken. They also do not certify a true error rate at most 5%.
A strict upper-confidence-bound-at-5% requirement generally needs a design below
that boundary, not repeated tuning until a seed prints 4.9%.

The date sign-flip test also needs its invariance/symmetry assumptions; 'exact
enumeration' is not automatically an exact test of arbitrary skewed mean-zero
returns. Current symmetric nulls do not fully stress a zero-mean lottery payoff.
EN490 introduces skewed null controls and a loss-bound-based alternative, with
the tested null and estimand stated precisely. It cannot prove a market edge.

The [exact local counterexample](skew-null44.json) makes this limitation concrete:
a mean-zero outcome of +100 with probability .9 and -900 with probability .1
produces five positive dates with probability .59049. The existing five-date
local p_pair returns .03125 on those five identical positives. Used as a general
mean-profit test, that local rule can therefore reject this mean-zero null at
least 59.049% of the time. The distribution is deliberately asymmetric, outside
sign-symmetry assumptions. This is not the false-positive rate of the full
EN477 pipeline, not a measurement on actual market returns, and not a correction
to historical cash. It shows why symmetric toy nulls alone are insufficient.

## What remains worth keeping

1. Verified full-premium cash/risk accounting and deadline-safe liquidation.
2. P21's distinct entry and runner/addition hypothesis, with its recent losses
   exposed. L's source-specific no-chase hypothesis, with its concentration exposed.
3. B's source-specific exit overlay, as a component: on matched two-lot B NIFTY
   campaigns it adds 3,639.50 ordinary, but it adds zero on P21's continuous
   NIFTY path. The cross study used normalized lots; porting it to actual lots
   is a separate question. Do not paste that exit onto every source.
4. All rejected starts and fixed bugs, including the integer overflow, as
   regression checks. No old result is silently overwritten.

## Why fifteen further families can be useful, and when they cannot

There is now a concrete adapter gap to repair, an unnecessarily narrow native
test scope to widen, a parent ranking to reconsider and an evidence-design
problem to correct. These justify a finite next phase. They are not proof that
the next phase will be profitable.

The proposed architecture separates signal, contract, economic admission,
execution and evidence state. It tests surviving sources under actual units,
then only a few genuinely additional information sources. It does not reopen
retired candle transforms, early-add grids, universal OI vetoes, unsupported
Kelly sizing or winner-specific exit tweaks. If these repairs and supported
new inputs do not establish positive paid value, stop that source set.

A numeric milestone such as EN500 cannot manufacture a successor. Confidence
that we will earn has to come from faithful prospective outcomes, not the
amount of compute already spent. A 10,000 loss allowance is a ceiling and
cannot supply missing predictive information.

This review inventories retained Dev research evidence. It does not establish
that only two recorded days exist anywhere on the machine: Production and the
operations/download directories were not newly exported or inventoried here.
Any additional supplied evidence needs its actual hashes, schema and coverage
assessment before being called either available or unavailable.
