# What round24 actually taught

This is a recommendation review, not another scored strategy round. `review-check25.json` verifies
all 75 artifacts bound by round24's completion manifest and independently sums premium/fee cash
events for the three reported EN251:0002 campaigns. No new financial score was computed. The
previous result commit is `bc45f27bcb655608dff1ffd3747079697ff9e511`; its source is unchanged.

## The positive result and its limit

The three modeled expiry results are +245.14, +2016.09 and −510.87: total +1750.36. The SENSEX
winner buys two 20-share lots at52.25 and sells at104.05. This shows a setup can capture an option
near-doubling under the declared model. It does not establish that the setup forecasts these days
reliably or that an actual broker would fill those prices. Removing that day leaves −265.73.

The preselected central mechanism did not trade on the two new dates. EN251 was highlighted from
the subsequently exposed grid. Four identical EN251 cells are one path, not four replications.

## Entry and exit are coupled

On Nov19 the additional-five-second buy fills at53.75 instead of52.25. After the profit lock arms,
110% of entry means59.13 rather than57.48. The modeled bid at the brief pullback lies between
these floors. The higher-entry case exits at57.20 and earns85.60; the lower-entry case holds and
later earns2016.09. An additional15s entry delay happens to cost less and retains1992.08.

The right inference is that the rule is sensitive to entry price and the path near a threshold.
It is not evidence that every time stop is too early, that slower execution is better, or that
removing stops would solve expiry trading. Initial loss safety and soft profit protection need
separate experiments. Their requested levels are never guaranteed fill prices.

The inherited lease template in these new entries has a24-minute base hold, a3-minute progress
lookback and8-minute renewals after its arm. Do not accidentally describe or implement it as an
eight-minute base hold. One numerical unit, one clock and one layer of safety must be changed at a
time. New proposal values are study neighborhoods, not chosen live settings.

The old `_decide` also labels an exit STOP or TRAIL according to whether its current level is below
or above entry. That label does not identify its producer:an armed peak trail can still be below
entry and be labelled STOP. A new adaptive exit must record INITIAL_PREMIUM,INITIAL_STRUCTURE,
PEAK_RETENTION,ENTRY_LOCK and LEASE_FLOOR separately. Otherwise “delay only trailing exits” can
miss the intended mechanism,or “delay STOP” can weaken genuine initial protection. This is an
implementation contract to repair prospectively,not a discovered cash-accounting error.

## A more precise futures diagnosis

Read-only inputs at the already-exposed original entry decisions are in `signal-inspection25.json`.

|Decision|Completed-minute 10m index/future change|Current future age|Five-second future change|Observation|
|---|---:|---:|---:|---|
|SENSEX Nov19 14:09:35|+141.47 / +137.95|5s|Unavailable|Long context aligned; short derivative/noise history unavailable|
|NIFTY Nov23 13:56:20|+17.50 / +25.10|1s|−0.30|Fresh, long context aligned, small short opposition|
|NIFTY Nov17 13:07:20|−46.25 / −52.00|1s|−4.20|Both index/future events present for the winning put|

The small NIFTY opposition is tiny relative to its estimated futures noise. A zero threshold can
separate these known cases without being useful on new data. The family must therefore vary an
explicit noise band and include activity-matched controls. These days are fixtures, not validation.

There is also an attribution limit in the previous comparison. `signals24.info_events()` calls
`trend(..., need_future=...)`; that flag changes impulse accumulation and context generation, not
only a final veto at one fixed index event. The comparison is a valid comparison of whole streams,
but it does not isolate a final futures filter. The next family must generate one immutable master
opportunity stream, then apply information policies to the same event identities. Missing,
neutral, fresh-opposing and fresh-agreeing evidence must remain separate states.

## What was not tested by an inert exit result

EN253's primary exit experiment uses parent plans. That parent's recent campaign won, while the
new EN251 stream's Nov23 losing call was not part of that primary entry book. An inert parent-exit
result is not a verdict on exits for the new stream. The next exit families must use EN251 entries
explicitly, plus same-entry diagnostic comparisons and a full admission/cash replay.

## Activity and component portability

EN246:0002 removes four old NIFTY trend campaigns with combined net −1557.70. Its paired benefit
after removing the two largest improvements is only72.26, and its2026 result is still−759.73.
This is a modest routing hypothesis. It should be tested inside the existing strict EN243 stream,
with that stream's exact thresholds and reservation rules, not used to justify a broader stream.

The broad EN255 book trades129/197 days and wins36, but loses10210.07 in2026 and its continuous
wallet ends with net−4148.39. More trades do not convert uninformative moves into an edge. The
short-horizon OI variants lose too. Original OI, entry timing, contract choice and lease behavior
were a conjunction; a feature's historical benefit is not a transferable guarantee.

The coarse-context/native-entry adaptation and minute analogues are explicit research choices.
Do not assume a threshold measured on five-second efficiency has the same meaning on completed
minute efficiency. Retain both representations and compare them; do not silently lower a threshold
until the evaluator becomes active. Phase-zero activation checks remain necessary.

## Testing limits to repair prospectively

- Exact financial reconstruction and fresh-process parity establish internal correctness, not
  realistic liquidity. One-second volume participation is not the exchange order book.
- The corrected Nov17 quote diagnostic is intention-level. It cannot establish portfolio exits,
  passive fills, cancellation acknowledgement or late-fill safety.
- The first quote timing bug and first supplemental fee-checker error are preserved. They did not
  change the main score. No evidence was found here that a hidden money bug explains every loss.
- Some combined control wallets were absent. Require every candidate's matched control in every
  claimed cohort/controller/scenario before computing a screen; missing controls must fail closed.
- Alias controls such as NO_HOLD cannot be required to beat themselves. Detect algebraic and
  observed aliases before ranking, while preserving the original published screens unchanged.
- Native E03.2 uses a different one-lot/day-cap contract. Compare same-cap and same-quantity books
  before attributing a raw net difference to intelligence or entry quality.
- Three native expiries cannot select and establish a successor. More permutations on them remain
  development. Preserve useful tail trades, but report dependence on them honestly and test new
  paths; do not choose a delayed entry because it rescues one recovery.

The next ten families attack these specific questions. The additional three are conditional
mechanisms, not a requirement to manufacture another broad parameter search. Normal F&O,
Production and all original round24 sources/results remain unchanged.
