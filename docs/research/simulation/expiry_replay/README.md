# Shared offline expiry replay

## Read first: when a trade-bar order fills

By default a trade-bar buy or sale takes the open of a bar that starts **after**
the decision. On a 60-second tape with decisions on the minute this is a full 60
seconds later, for entries, stops, targets and timed exits. The delay setting of
0.25 or 3 seconds does not change that. Count `proxy_open - decision` in saved
orders before reading any fill stress.

`BarRules(..., fill_at_decision_open=True)` is the opt-in prompt proxy: the bar
starting at the decision second may fill, with the usual outward rounding and
adverse ticks. It requires `delay=0`. That first trade can come before a real
order arrives, so it is an optimistic timing assumption, not an achievable
price. Check the tape's bars are stamped at their start, and that the signal
uses nothing from the filling bar, before using it. Defaults are unchanged:
with the switch off, 2,432 EN584 books and 3,824 EN604 books reproduce exactly.

## Opt-in external entry clock (EN604–613)

`simulate(..., period=60, entry_period=10, entry_phase=1)` admits a causal
external source on10-second clocks while retaining60-second option feature
bars and the original60-second management schedule. It never interpolates
prices; buys still use later eligible native opens. Defaults are unchanged.
`bar_cues` requires `allow_subnative_decisions=True` for this count-only
source clock. A minute option tape still cannot supply second-width prices.
Use the HYBRID_NATIVE_SIGNAL_MINUTE_EXECUTION_PROXY label and bind external
source availability independently. Do not call this subsecond execution.
52 shared tests pass;24 archived books/256 orders and401 raw chunks/158,831
packets reproduce. New fixture checks cover a :11 cue's already-completed
mark and later minute open, nonfill, invalid clocks and default identity.

Write a policy and a dated study manifest. Reuse this package for data access,
clocks, orders, fees, cash, the session-risk ledger, and independent audit.
The package lives in Dev research. Only the optional parity commands import
dated study code. The runtime and historical study files stay separate.

| Evidence | Decision clocks | Execution |
| --- | --- | --- |
| Sentinel TR01 sealed raw recorder chunks or retained NPZ | Received events or a configurable polling period, including 1, 10 and 60 seconds. Policies can also request completed received-price observations at chosen widths. | Later received bid/ask depth, dated lots and ticks, latency, TTL, whole-lot fills, optional whole-lot sale slices. |
| Breeze sealed trade-bar SQLite | Native one-second, genuine ten-second or minute bars. Fine bars can make wider completed features. Polling cadence and feature width are separate. | **One-lot trade-bar proxy.** Next eligible later bar open with outward tick rounding, specified slippage, fees and a buy limit. No bid/ask, resting fill, quote capacity, or receipt-latency claim. |

The output labels `RECEIVED_DEPTH_PROXY` and `TRADE_BAR_PROXY` are distinct.
Use separate studies for the two evidence lanes. Each arm/date begins with
one own-cash wallet. Within that book all admitted entries use the same FIFO
ledger. The defaults are â‚¹30,000 opening cash and a â‚¹10,000 session risk limit.
The engine reserves full premium and fees, charges gross realized losses,
releases confirmed principal, quarantines profits and keeps open exposure when
no sale is supported. It models a maximum of one simultaneous campaign and up
to six buy intents in this version. Additions, concurrent positions, carry
between dates, exchange queue priority and live broker execution need separate
contracts. The account engine does not decide whether a family has enough
independent evidence. Keep that decision in the proposal and count gate.

The shared tape, snapshot and freeze paths reject C1 dates, reserved sessions
and known C1 cache digests before decoding market data. An exposure label or
prospective flag cannot override those seals. The registry covers the parity
and native SQLite snapshots. Each development study still needs an affirmative
exposed-date roster. Raw SQL or old batch loaders outside this package require
their own equivalent boundary.

## Using a study

From the Dev root with Python 3.11 and NumPy, set
`$m = 'docs.research.simulation.expiry_replay'` in PowerShell. Create a new
study folder under `docs/research/simulation`. Use the full local path to the
study from any other shell or working directory.

1. Choose dates explicitly. Prepare one session manifest per date/index. Use a
   sealed dataset and declare which outcomes are already exposed. The normal
   count command does not open reserved/prospective tapes. The run requires an
   explicit `--allow-prospective` for an authorized prospective session.
2. Put the rule in a small Python module. For received depth implement
   `make_entry(parameters) -> fn(view) -> Intent | None`. Optional
   `make_exit(parameters) -> fn(position) -> fn(view, quote, sale_value)` can
   request a sale by reason. For trade bars use `make_bar_entry(parameters)`
   with the completed-bar view, and optionally
   `make_bar_exit(parameters) -> fn(view, intent, entry_open_clock)`.
   Risk stop, target and time exit are shared. The bar safety checks run at
   the declared polling cadence on available closes.
3. Create `study.json` with a registration describing the frozen proposal and
   admission rule. Include local dependencies imported by policy files.
4. Run `python -B -m "$m.workflow" count <study.json> --out <counts.json>`.
   It reports cues and source clock coverage where supported. It does not
   place, simulate, or price an order. Check coverage before committing a
   scoreable freeze.
5. Run `python -B -m "$m.workflow" freeze <study.json> --out <freeze.json>`.
   Commit the freeze and the study sources. `run` refuses a freeze that is
   uncommitted or differs from the current commit. The binding includes
   exact files, hashes of evidence via the session manifests, and Python and
   NumPy versions. Keep the files and source evidence stable during the run.
6. Run `python -B -m "$m.workflow" run <freeze.json> --out <ledgers.json>`.
   The engine independently reconstructs eligible fills, ledger cash, fees,
   realized net, pending and open risk, and ending exposure before publishing.
   Outputs are created exclusively and never replaced. Archive summaries and
   a checkpoint following the [family playbook](../../../agents/family-research/TESTING_PLAYBOOK.md).

The [example policy](example.py) illustrates the entry API. The quote view
supplies fresh as-of quotes, registered instruments and bounded history.
It excludes cross-instrument receipt ties by default. The older EN541
same-receipt batch convention is explicit via `exit_same_receipt_batch`; use
it for archived parity, and justify it separately in a new study. In a
clock-sampled arm set `"schedule": {"period": 1}`, `10` or `60`. An event
arm uses `"events": ["spot"]` or exact token IDs. For matched exit tests the
Python API `matched_purchase` runs an isolated purchase and refuses any
difference in timestamp, price levels, units or fees.

## Input examples

An abbreviated received-depth session manifest follows. Fill hash values and
the dated token/units from the verified instrument export. Optional
`allow_partial` defaults to false for TR01 raw input. It remains a coverage
decision whether the capture includes enough warmup and exit evidence.

```json
{
  "format": "tr01-kite-full-v1",
  "date": "2026-11-17",
  "underlying": "NIFTY",
  "index_name": "NIFTY 50",
  "future_token": 123456,
  "lot_units": 65,
  "tick_paise": 5,
  "strike_increment": 50,
  "otm_strikes": 4,
  "calendar": {},
  "tariff": {"label": "declared proxy", "lot": 65, "fixed": 2360, "buy_rate": 0.0005, "sell_rate": 0.0015},
  "instruments": {"path": "_local/2026-11-17/instruments.jsonl", "sha256": "<hash>"},
  "export_manifest": {"path": "_local/2026-11-17/manifest.json", "sha256": "<hash>"},
  "exposure": "EXPOSED"
}
```

Use `tr01-npz-v1` plus a `packet` path/hash to load a retained NPZ. With a raw
export the recorder's manifest pins each chunk; `run` reads and checks those
chunks as part of ingestion. It does not copy or export a running Production
capture. The original recorder saves five levels per side for its subscribed
chain. A recorded day is still subject to gaps, coverage, subscription and
exchange-time freshness checks.

For Breeze, existing sealed snapshots from the
[retained inventory](../2026-11-28-expiry-budget-amendment/inventory47.json)
are directly usable when their selected index and option series are eligible.
For other supplied dates, read the existing on-disk archive into a small
sealed copy. Example:

```powershell
python -B -m "$m.bar_snapshot" --source <existing-breeze-history.sqlite> --out <Dev-study/_local/dates.sqlite> --native 1 --session NIFTY 2026-11-17 --session SENSEX 2026-11-05
```

The helper does not call Breeze. It preserves rows for the requested dates
and interval. Build the session manifest with `format: "breeze-sqlite-v1"`,
`date`, `underlying`, `lot_units`, `tick_paise`, `lot_basis` (dated evidence
or explicitly normalized units), `calendar`, `tariff`, `exposure`, and
`database` with snapshot path/hash. Include `native_seconds` (1, 10 or 60),
`availability_lag` in seconds, and `future_expiry` (ISO date or null).
Multiple futures require a dated selection. The native ten-second table
contains option bars; use one-second underlying evidence to derive aligned
wider features when 10s index/futures are unavailable. No upsampling.
By default aggregation requires every constituent native interval. A declared
partial-bin study retains the source interval count and the last observed endpoint.

The study manifest uses one schema for both lanes. A Breeze arm additionally
declares `"bar_rules": {"feature_seconds": 10, "slippage_ticks": 1}`.
A native minute proxy needs enough TTL for a later open and earlier flat
request time to leave the specified arrival plus a full native interval.
These are declared experiment settings.

```json
{
  "family": "EN...",
  "registration": "Exact proposal identity, matched control and count gate",
  "sessions": ["session-1.json", "session-2.json"],
  "arms": {
    "event": {"policy": "rules.py", "schedule": {"events": ["spot"]}, "settings": {"delay": 0.25}},
    "one-second": {"policy": "rules.py", "schedule": {"period": 1}, "settings": {"delay": 0.25}},
    "ten-seconds": {"policy": "rules.py", "schedule": {"period": 10}, "settings": {"delay": 0.25}}
  },
  "dependencies": []
}
```

## Parity underlying for minute-index expiries (opt-in)

For an expiry with one-second option bars but only a one-minute index, use the
`breeze-parity-u-v1` session format. Build its mixed snapshot with
`bar_snapshot.mixed_snapshot(source, target, underlying, day)`: it copies that
expiry's 1 s option rows and the day's one-minute index rows inside SQLite and
refuses an existing target. The manifest has the same fields as a native bar
session, with `native_seconds` 1, `availability_lag` 1 and no future. A
`PROSPECTIVE` snapshot or tape needs the explicit prospective flag.

* `view.spot` is U(e) = K + CE - PE from positive-volume closes aged 0 or 1 s.
  It is **close-only**: open, high and low are None and it cannot be
  aggregated. U(e) is visible from e+1. Its close is the double
  (K + CE) - PE evaluated left to right; `round(close * 100)` is the exact
  value in paise. The two readings differ only against an exactly tying price,
  so a policy must declare which it compares.
* `view.parity` gives the strike, the 09:15 one-minute index open in paise and
  the two strike-K tokens from 09:16:00; before that it is None.
* `view.minute_index` is the one-minute index token. Ask for it at width 60;
  a bar is visible only after its end plus the lag.
* The tape refuses any other row, so a native 1 s index cannot reach a policy.
  Parity and native sessions cannot share a study.

`"bar_rules": {"feature_seconds": 1, "slippage_ticks": 1,
"no_better_than_last": true}` opts into the buy stress: the fill is the higher
of the next-open proxy and the decision close rounded up to the tick plus
slippage. Above the ceiling, the next eligible bar within the TTL is tried,
else nonfill. Sales are unchanged. With that rule, or on a parity tape, every
attempt records `decision_close`, and `audit_bars` rebuilds both. It works on
native-width bars only. Without it, native ledgers are unchanged.

## Opt-in late calendar and cash settlement (EN636-EN641)

For an expiring option held to the exchange's settlement value, in the trade-bar lane.
Everything is opt-in; with the defaults every earlier book is unchanged.

* `Calendar.late_expiry()`: decisions from 15:00 through 15:28:00, management ends at
  15:29:00, the last fill is a bar that starts by 15:29:59.
* `BarSession.settlement` (`Settlement(price_paise, source)`): the official settlement
  index value of that session, in the manifest and so in the freeze hash.
* `Tariff.exercise_rate` / `exercise_fixed`: dated STT plus charges on the intrinsic
  value, and the exercise brokerage in paise (at most the per-order fixed charge). An
  option that expires worthless costs nothing; a barely in-the-money one can cost more
  than it pays.
* `BarRules(cash_settle=True)`: a position still open at the flat clock is not sold. It
  gets a `SETTLE` order at intrinsic value (call `max(S-K, 0)`, put `max(K-S, 0)`, whole
  lot, paise). The mark-based net stop and target are not applied. A study's own
  `exit_policy` / `filled_exit_policy` can still sell early at the next later bar open; if
  that sale finds no later fill the position settles and the attempt records
  `exit.unfilled` and `EXIT_NONFILL_SETTLED`. Needs `hold` to reach the flat clock.
* `BarRules(one_position=True)`: the first filled position ends the session's entries.
* `audit_bars` rebuilds the settlement order from the raw strike, right and settlement
  value and checks the exercise charge; `audit_money` reconciles it as a sale with those
  charges. `test_settlement.py` has 18 cases (hand-computed money, put, worthless, tiny
  intrinsic value, no stop, early sale, unfilled sale, one position, tampering, the
  15:00-15:30 calendar, the manifest and workflow path, old manifests).

A buy decided at 15:28:00 fills on the 15:29:00 bar open at the earliest; there is no
decision at 15:29:00. Minute bars are start-stamped, so a decision at clock 15:t:00 sees
the bars up to the one that started at 15:(t-1) when `availability_lag` is 0.

## Verification and data status

```powershell
python -B -W error::RuntimeWarning -m unittest "$m.test_engine" "$m.test_bars" "$m.test_cp_underlying"
python -B -W error::RuntimeWarning -m "$m.parity"
python -B -W error::RuntimeWarning -m "$m.raw_parity"
```

The two parity commands need the local November 17 artifacts identified in the
[EN553 checkpoint](../2026-11-28-expiry-en553/CHECKPOINT.md). They reproduce old
exposed engine controls and do not score a new policy. See [verification and
handover](CHECKPOINT.md) for results, data availability and scope.

An opt-in `Intent.entry_deadline` further caps a buy's lifetime in either
lane. An order cannot be requested at or after the deadline. A later eligible
fill at the deadline is allowed. Both independent audits check the interval.
`BarView.recent` returns a bounded causal slice of available completed bars.
For an index-only study, the Breeze snapshot flag `--spot-and-options` binds
the canonical index stream and expiring options and omits futures.

For a fill-sensitive S exit, pass the optional `filled_exit_policy` to
`simulate`. Its factory receives the entry-time `BarView` and immutable
`FilledBarPosition` carrying actual paid premium, fees, quantity and clock.
It returns a function of the later available view and the shared fee-net
modeled sale value. The original stop, target and flat checks retain
priority. The policy is responsible for its own freshness bound on the
quoted mark. `matched_bar_purchase` isolates an archived model purchase,
checks the reproduced token, packet, quantity, price, fee and clocks, and
then applies that exit against the same tape in a fresh wallet. Report
isolated exit attribution separately from whole-book opportunity cost.
