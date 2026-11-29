# Source/receipt review supporting EN604–613

Scope: inspected saved reports, summaries and source, not an independent
rerun of EN594–603. No raw market tape was read this planning turn. Dev
base `162fb5f0bcd3c62e97204b3c146c0eca3ef3ab2e`.

## Local evidence

* [EN594–603 report](../2026-11-29-expiry-en594/REPORT.md), individual
  EN595/596/597/598/601/603 reports and [checkpoint](../2026-11-29-expiry-en594/CHECKPOINT.md).
  The same author wrote replay and second reconstruction; this is not an
  independent validator verdict. The saved verification is hashed below.
* `EN596-cache.json`, `table594.own_signal_scope` and
  `2026-11-03-expiry-e031/lab.py:directions`: id-keyed pure-signal caches
  can return arrays from another tape when Python reuses an address. The
  latest report's first contaminated table was rejected. EN584 appears
  protected by its existing clearing order; older callers are unreviewed.
* `EN597-results.json`, `clock597.clusters` and `history`: 13 admitted
  source dates, 27 retrospective same-side clusters, 16 single-phase, no
  5/6-phase cluster. Clusters extend until a gap exceeds60s; final cluster
  memberships are retrospective and cannot be first-entry inputs. EN605
  replaces that routing with bounded causal episodes, without rewriting
  the old descriptive result.
  A saved-count-only split this turn gives NIFTY22 union episodes/eight
  dates, nine >=2-phase episodes/five dates, three >=3/two dates; SENSEX5
  union/two dates, two >=2/one date. No new signal or price was generated.
  This limits the present monetary phase pilot to NIFTY and prevents an
  unattainable ten-additional-event gate or pooled support claim.
* Native aggregation in `clock597.py` uses observed trade rows to build
  partial bins, leaves empty intervals missing, and records coverage.
  Passing date-level parity does not certify a full native option menu
  or every sub-minute component's quote freshness. EN606 binds these
  limits and has an explicit slower minute-option expression path.
* `EN596-cross.json` and
  `2026-11-21-expiry-en161/policies14.py:crossing`: the ₹1,250 source
  reserve test precedes wallet entry. The retained variant is EN166:0004,
  approach_noise0 / premium_confirmation2 / hold24. It anchors strikes at
  13:00, uses a prior ten-minute basis, chooses one candidate in its fixed
  ordering and marks a strike seen after selecting a signal. Removing
  that gate changes later seen-state opportunities too. Preserving those
  semantics is necessary to reproduce the count contrast.
* `EN598-599-results.json`, `EN598.md`, `EN601.md`: morning totals are
  positive across16 settings but lose under stricter fills without the
  best two dates, and lose in2024/25. The 2026 pre-noon chain is missing;
  isolated one/two-contract rows are not a fair chain. Under stricter
  fills, no-eventual-E03-signal dates lose ₹1,982.58 whereas no-eventual-
  E03-purchase dates gain ₹852.92. Both retrospective labels differ from
  P21-inactive dates and are unsuitable trading gates.
* [Matched benchmark](../2026-11-29-expiry-en584/EN584.md): 18 common
  normalized P21/E03 buys and seven E03-only buys. EN611 must reuse this
  result if its normalized complement is an alias. Native management is
  a separate, conditional source-specific question.
* [Shared replay contract](../expiry_replay/README.md): distinct Q/S
  evidence, one-lot trade-bar proxy, no paid-add/carry support in the
  shared engine. Native P21 integration needs an explicit tested adapter.
* Current EN lessons, registry, role, root navigation and workflow were
  read. EN604–613 were free in the current registry. The old generic
  aggregate-candle model/range/retest failures remain retired; no new
  post-result year or direction rescue is proposed.

## External primary references checked

* [Bailey, Borwein, López de Prado, Zhu: The Probability of Backtest Overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf).
  Repeated selection can overstate historical performance. The paper
  does not provide a Sentinel-specific overfitting probability merely
  from an EN count. Use limited frozen contrasts and new observations.
* [Kite Connect order documentation](https://kite.trade/docs/connect/v3/orders/).
  Order acceptance is not execution. Neither the one-second source data
  nor the phase consensus proves a real broker fill or capacity.

These sources inform experiment design. They do not certify phase consensus,
SENSEX cap removal or midday profitability. The new hypotheses arise from
the inspected project evidence and must be tested under the declared lanes.
