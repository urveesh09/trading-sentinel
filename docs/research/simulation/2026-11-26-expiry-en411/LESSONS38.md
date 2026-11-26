# What the ten families actually changed

Every amount below is a normalized historical model result. Counts are unique dates; repeated controller, fill and stress paths are not independent evidence.

| Family | Best minimum PRIMARY incremental net, NIFTY | O/A changed dates | O/A activation dates |
|---|---:|---:|---:|
| EN411 (EN411:0002) | -7,406.86 | 16 / 15 | 0 / 0 |
| EN412 (EN412:0004) | 0.00 | 0 / 0 | 0 / 0 |
| EN413 (EN413:0004) | 824.63 | 1 / 1 | 1 / 1 |
| EN414 (EN414:0004) | 0.00 | 0 / 0 | 0 / 0 |
| EN415 (EN415:0004) | 0.00 | 0 / 0 | 0 / 0 |
| EN416 (EN416:0004) | -947.17 | 2 / 2 | 2 / 2 |
| EN417 (EN417:0004) | 0.00 | 0 / 0 | 0 / 0 |
| EN418 (EN418:0003) | 66.71 | 18 / 9 | 0 / 0 |
| EN419 (EN419:0004) | 0.00 | 0 / 0 | 0 / 0 |
| EN420 (EN420:0004) | -245.19 | 3 / 2 | 0 / 0 |

An activation is an intent/read that passes its new condition, not necessarily a different fill. See ANATOMY.json for unchanged B aliases, actual order-path changes, new exit reasons, every affected date, and ordinary/adverse fill-selection attribution.

## Why the best apparent improvement is small

EN413:0004 changes only 2026-07-21 in the PRIMARY ordinary/adverse wallet. It cancels an initial bearish entry when the arriving index and futures opens reverse against the signal, and keeps the later bullish opportunity. Ordinary day net changes from -416.04 to +408.59; adverse from -539.45 to +343.64. That is a saved bad first entry on one exposed date, not a broad new forecast.

The age-one counterpart EN413:0002 has the same on-time trades but entirely abstains after a one-minute purchase delay. It cannot be preferred on its displayed on-time profit alone.

## Delays and costs

The inherited arm named initial_plus1 passes entry_delay=1 without overriding add_delay. In the actual engine, the extra minute therefore applies to initial purchases AND additions. This report calls it purchase delay; it is not proof of isolated initial-order transport latency. Every compared B arm has the same setting. No sub-minute speed or exchange queue is established.

Adverse net can exceed ordinary net because execution limits can refuse different trades, not because worse fills improve the same investment. ANATOMY.json reports shared exact decision/contract/quantity tranches and fill-model-exclusive P&L.

The EN412 correction changes intended quantity traces. The accepted V3 path uses the actual effective limit and recorded current capacity. Every fee and whole-lot count is independently checked. A sizing benefit, if present, is still leverage/cost amortization rather than entry information.

## Evidence and remaining boundaries

13 mechanics tests; 70 unaffected ledgers byte-identical after V3; separate financial/fill/rule checks, 14 fresh-process paths and every archive member decoded. See verification.json and supplemental-verification.json for exact counts. Original B feature/safety code remains inherited, not a new independently reimplemented strategy. Historical dates/lot/tariff/depth are not exchange-execution verified. No prospective qualification, push or deployment.
