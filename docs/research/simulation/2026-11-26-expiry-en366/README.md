# EN366–EN380: forecast, path-payoff, management and capital families (Dev research only)

## Read first

1. [IMPL36.md](IMPL36.md): every executable clarification and Amendment A, all fixed before money.
2. [EVAL36.md](EVAL36.md): the frozen metrics and verdicts.
3. The proposal: [README](../2026-11-26-expiry-en366-plan/README.md), [CONTRACT36](../2026-11-26-expiry-en366-plan/CONTRACT36.md), [FAMILIES36](../2026-11-26-expiry-en366-plan/FAMILIES36.md) and [PROTOCOL36](../2026-11-26-expiry-en366-plan/PROTOCOL36.md) (`a1175116`).

## Scope

- **Settings and cases:** the 82 proposal settings (12 diagnostic, 70 monetary) become 248 registered cases. The extra cases are contexts, named controls and 11 archived references; none of them counts as a discovery.
- **Minute lane:** 197 NIFTY and 63 SENSEX expiry afternoons. Model books use the common calendar from each index's 41st date (157 / 23 dates). The references and their calendar re-scores are kept separately.
- **Native lane:** NIFTY core (Nov 3/9), plus NIFTY_PARTIAL (Oct 27) and SENSEX (Nov 5/12), each labelled separately.
- **Exposure:** all of it is exposed history. Nothing here is a holdout, a qualification or a live candidate.

## Pipeline

All commands run with `C:\Users\Urveesh\sentinel-ml-venv\Scripts\python.exe -B` in this folder.

```text
labels36.py 4              # one-lot engine-run action labels (counts only)
specs36.py                 # chronological forecasts and held-state heads (counts only)
run36.py parity            # archived references reproduced by dict equality with hooks36 installed
test36.py --receipt        # mechanics tests
run36.py counts 4          # activity only (phase0-36.json)
run36.py prepare           # executable freeze, then commit
run36.py score 4           # once
verify36.py pre|post       # independent reconstruction (written separately from IMPL36 only)
stress36.py 4
diagnostics36.py           # EN366 waterfall, EN372 native feasibility
evaluate36.py
report36.py
```

## Result

The score ran once from freeze 36b (`132cb9df`): 1,221 ledgers, verified.
- No forecast is FORECAST_USEFUL, and no row is a DEVELOPMENT_LEAD. Among NIFTY minute PRIMARY books, 146 are INCONCLUSIVE and 7 are NO_LEAD.
- V0 abstains almost always.
- Every model's top-ranked actions lose after costs.
- A one-minute delay removes every positive model row.

See LESSONS36.md.

## Status

Research files only. There is no Production, runtime, normal F&O, configuration, broker, provider, recorder or download action. Nothing is pushed or deployed. Large inputs and ledgers stay in `_local` (hash-bound in `freeze36.json`, not committed).
