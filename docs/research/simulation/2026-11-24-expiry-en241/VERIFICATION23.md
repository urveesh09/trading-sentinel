# Verification and reproduction: EN241–EN245 (round 23)

**Scope.** Dev research only, on branch `codex/production-correction-hedge-p0`. There was no change to Production, runtime, normal F&O, capital, configuration, broker, Telegram, providers or forward registrations. Nothing was pushed or deployed.

## Chronology

| Commit | Role |
|---|---|
| `90d527dd` | Round-22 results, which this round's design used |
| `09dce737` | Round-23 sources, registry, effective settings and pre-score receipts frozen (`freeze23.json`) |
| results commit | One score, verification, reports and lessons |

## Checks

| Check | Result |
|---|---|
| Parity (`parity23.json`) | **15/15 exact**. P21, NO_ADD, PARENT_FIXED, NATIVE and an EN239:0008 replicate through the new dispatcher, each equal to the archived round-22 records on NIFTY, SENSEX and BOTH |
| Tests (`test23.json`) | **10 PASS**. They cover the registry and its declared alias, the LATE template, the trend gate (TREND state ∩ CUSUM), fade side and efficiency, round-22 pass-through, stream merge with parent priority, lease management on LATE plans, no-lookahead on real tapes (truncation), cash identity, and a PROTECTED wallet rebuild |
| Phase zero (`phase0-23.json`) | Counts only, asserted money-free: 35 ACTIVE, 23 BELOW_SUPPORT_FLOOR, 2 PATH_ALIAS |
| Score | 71 configurations × 3 cohorts = 213 indexed ledgers (192 unique), 171 s. **Nominees: none** |
| Reconstruction (`verification23.json`) | **PASS** on every unique file. 224,762 fee events, 1,070,799 marks and 384 wallets were rebuilt from the tape with the round-20/21 reconstructions. Rule rechecks: 3,347 round-21, 24,034 round-22 (exits, streams, add sizes; corrected `verify22b`) and **90,652 round-23**. The round-23 rechecks recompute every admission with separately written CUSUM and persistent-state code, plus fade efficiency and side and the sleeve of every lease entry. **17 fresh-process reruns byte-identical.** Screens re-derived equal `results23.json` |

## Reproduce

Run with `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B` in this folder:

```text
python -B test23.py --receipt
python -B run23.py parity
python -B run23.py phase0
python -B run23.py score      # refuses unless freeze23 sources are committed and unchanged
python -B verify23.py
python -B report23.py
```

## Caveats

1. **Designed from round-22 results on the same history.** The gate values, the exits, and the decision to test size with a cash floor all came from looking at round-22 outcomes. Passing screens here could not have been independent confirmation.
2. **Ledgers (`_local/score23`) are not committed.** They are hash-indexed in `ledger-index23.json` and reproduce byte for byte from the frozen sources.
3. **EN245's 3,750 cap applies to both streams**, because the engine has one settings cap.
4. **Shared model limits:**
   - normalized 65/20 lots;
   - minute bars, so there is no queue position;
   - the adverse fill model is an assumption;
   - the stress panel is not re-run this round.
