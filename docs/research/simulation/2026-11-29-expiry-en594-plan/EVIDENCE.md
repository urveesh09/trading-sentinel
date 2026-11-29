# Evidence reviewed for the inactivity-first plan

Planning source/receipt review, not an independent rebuild of EN584–593.
Dev base `3455c99431eeb340556da37a8827b6f5fce81747`. Production working-copy
HEAD read-only `55b5e9422d0262091719042daf4a72dbe9c94d6c`. No runtime logs,
container environment, live data or broker orders were inspected this turn.

## Local records and limits

* [Latest report](../2026-11-29-expiry-en584/REPORT.md), EN584/585/586 reports,
  DISPOSITIONS, source-counts, inventory, benchmark/sleeve/forward freezes and
  verification receipt. The counts and summaries are checked as saved
  records; their raw market inputs were not reloaded or repriced.
* [Prior clock diagnosis](../2026-11-27-expiry-en516-plan/DIAGNOSIS46.md):
  historical E03 first-refusal table and four-clock explanation. This is
  a prior 197-date panel, not the current 76-date benchmark. Its low-ER
  count is a short-circuit first failure, not a marginal gate effect.
* [EN523](../2026-11-28-expiry-en516/EN523.md): received no-pullback
  continuation lost on the sole exposed Q expiry. EN599 may not disguise
  that same immediate purchase as a new strategy.
* [EN564–573](../2026-11-28-expiry-en564/REPORT.md): broad retests,
  directional changes, morning/all-day continuations lost; EN573 depleted
  intents before parent afternoon clocks. Reopening needs effective new
  events/data, not another name or time multiplier.
* [Lessons](../../../agents/family-research/EN_LESSONS.md) and
  [registry](../../../agents/family-research/EN_REGISTRY.md): lineage and
  nearest attempts for each proposed mechanism. Registry tags are
  heuristic navigation, not certified outcomes.
* EN14's ANATOMY3 second wave improved on chasing an impulse but still
  lost in two of three years. EN283's written proposal uses a .60 router,
  sigma retracement/recovery thresholds and a five-minute timeout. EN306's
  `signals29.aux` explicitly retains raw impulses from UNCERTAIN until a
  later TREND transition. EN599 instead certifies ER >=.70 before the
  pullback and keeps E03's current pullback/resumption tests. This is a
  precise difference to inspect, not evidence that it will earn. Event
  alias checks against all three remain mandatory before money.
* `python-engine/expiry_e02.py`: `signal`, lines 133–167 at base; exact
  twelve-bar validity, 13:00/15:00, ER .7, 4-ATR extension, pullback,
  resumption and futures tests. Read-only Production source SHA256:
  `fcc24174ecf7746ea55aad6a2ef1e78bf24eed1089220a61d591a4052420ad47`.
* `python-engine/scheduler_setup.py` lines 1301–1303 at base: ten-second
  expiry polling. `expiry_paper.py` starts recording at 12:47. Neither
  establishes millisecond decisions, actual fills or whole-day recording.
* EN584 `attribution.py`, `minute_inputs.py`, `preflight.py`, `gate_reports.py`
  and `benchmark.py`: 780–900 funnel, archived EARLY fallback, unknown prior
  OI state, common expression and admission limits. EN585 does not have
  full simultaneous raw E03 predicate failures.
* `2026-11-18-expiry-en71/en_lab7.py`: E03_ENV start780/end870 and
  `signals7` binding; `2026-11-18-expiry-en111/families10.py` EN87 window;
  EN96 `signals9.py` dispatch/feature source. These explain EN589's inner
  window blockage and why a morning clone is a declared policy amendment.
* Shared replay README: S one-lot limitations, Q distinction, no adds/carry,
  seals, later execution and independent audit contracts. All prospective
  and protected outcomes stayed closed in this planning task.

## Primary external references checked 2026-11-29

1. [NSE CAS 2.0 / derivatives FAQ, updated November 6, applicable December 7](https://nsearchives.nseindia.com/web/mediaattachment/2026-11/FAQs_for_CM_and_FO_FOR_CAS_2.0_20261109152618.pdf).
   Pages 1/3/5/6 identify the effective date, 09:15 normal open and
   15:30 cessation for expiring index derivatives. This supports the
   distinction between expiry date and strategy window. It does not
   establish every earlier NSE/BSE date's calendar or legal auction fill.
2. [Kite Orders](https://kite.trade/docs/connect/v3/orders/), placement and
   status sections: registration/acknowledgement does not establish
   execution. It gives no measured Sentinel end-to-end latency.
3. [Kite WebSocket streaming](https://kite.trade/docs/connect/v3/websocket/):
   last-trade/exchange timestamps and five-level depth are distinct fields;
   index packets differ. A bar or an unchanged last trade is not a fresh
   executable order book or proof of exchange queue position.
4. [Cont, Kukanov, Stoikov, The Price Impact of Order Book Events](https://arxiv.org/abs/1011.6402).
   Reports contemporaneous US-stock price/OFI relations. It does not prove
   India expiry prediction. EN590 was rightly blocked by missing joint Q
   dates; this plan does not relabel old static imbalance or assume that
   causal explanations imply an observable paid forecasting edge.

The staged-trend mechanism in EN599 is a new *hypothesis from the inspected
predicate interaction*, not a strategy certified by these papers. All numbers
remain proxy research; broker charges and historical volume/depth assumptions
retain the preceding reports' limitations.
