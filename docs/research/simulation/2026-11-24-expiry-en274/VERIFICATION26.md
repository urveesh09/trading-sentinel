# Verification and reproduction: EN274–EN278 (round 26)

**Scope.** Dev research only, on branch `codex/production-correction-hedge-p0`. There was no change to Production, runtime, normal F&O, configuration, broker or providers. Nothing was pushed or deployed.

| Commit | Role |
|---|---|
| `a7669595` | Round-25 results, which this round's design used |
| `b98f3642` | Round-26 sources, registry, effective settings and receipts frozen (`freeze26.json`) |
| results commit | One score, verification, stress panel, reports and lessons |

## Checks

| Check | Result |
|---|---|
| Parity (`parity26.json`) | **26 archived records exact:**<br>• REF26 S60 / P21 / TL60 equal round-24 REF24 STREAM60 / P21 / TREND_LEASE60 (NIFTY, SENSEX, BOTH; LEGACY and PROTECTED);<br>• REF26 TL50 / TL55 equal round-23 EN241:0002 / 0004.<br>**Identity:** EN278 ₹2,500/LEGACY equals EN274 EARLY/2% in money and tickets.<br>**Cross-round check (reported, not asserted):** EN275 gate 0.60 / 2% equals round-25 EN266:0001@TL60 on NIFTY. It differs on SENSEX, where EN266's noise term binds |
| Tests (`test26.json`) | **11 PASS:**<br>• registry and comparators;<br>• the stream-scope limit never touches parent orders, and ALL_SCOPE does;<br>• stream cap ₹2,500 under a ₹5,000 parent;<br>• retries bounded by the window, the trend state and 6 submissions; NO_RETRY never retries;<br>• cash identity; restart byte equality;<br>• **no-lookahead by future perturbation on real minute tapes** for the five central cells |
| Phase zero (`phase0-26.json`) | Counts only. EN276's window W is inert (W = 1/3/5 give identical paths) |
| Score | 55 configurations → 294 ledgers, one run, 5 workers |
| Reconstruction (`verification26.json`) | **PASS on all 294 files.**<br>• 176,448 fee events and 743,722 marks rebuilt (round 24's `verify24.finance`);<br>• 101,920 wallet-days with the round-21 controller;<br>• 52,392 separately coded rule rechecks: capped limits, stream cap, add chase, retry window and trend state;<br>• 6 fresh-process reruns byte-identical |
| Stress (`stress26.json`) | 60 rows: central cells vs comparators under +1 / +2 bar entry delay, +1 bar sell delay, participation 0.1, and extra spread 1 and 2. Participation and spread do not act on minute tapes (orders are small; the inherited minute fill model ignores the spread stress) |

## A verifier bug, found and fixed

`verify26.py` is frozen, so the fix lives in `verify26b.py`. The failed log is kept as `_local/verify26-failed1.log`.

`rules` capped a retried EN276 fill at the retry bar's ask. A retry deliberately keeps the limit of the campaign's **first** decision. The check now uses that first BUY_INTENT bar. No ledger or result changed.

## Reproduce

Run with `C:\Users\Urveesh\sentinel-ml-venv\Scripts\python.exe -B` in this folder:

```text
python -B test26.py --receipt
python -B run26.py parity
python -B run26.py phase0
python -B run26.py score      # refuses unless frozen sources/receipts are committed and unchanged
python -B verify26b.py
python -B stress26.py
python -B evaluate26.py
python -B report26.py
```

## Caveats

1. These slots were designed from round-25 results on the same exposed history. Passing the screen is not independent confirmation.
2. Ledgers (`_local/score26`) are not committed. They are hash-indexed in `ledger-index26.json` and reproduce byte for byte.
3. Native sessions were not run: the three native days contain no trend-stream campaign.
4. Model limits:
   - normalized 65/20 lots;
   - minute bars;
   - an immediate-or-cancel limit order against the next bar's modelled fill;
   - the adverse fill model is an assumption. Under ordinary fills the EN275 gain is about half.
