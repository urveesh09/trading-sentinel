# Verification and reproduction: EN201–EN210

Dev research only, branch `codex/production-correction-hedge-p0`. There was no change to runtime, Production, normal F&O, live capital, configuration, broker, Telegram, provider, Docker or forward registration. Nothing was deployed. Unrelated dirty files and other agents' unstaged doc edits are preserved.

## Chronology

| Commit | Role |
|---|---|
| `edfa8cb6` | Source, registry, effective settings, data bindings and pre-score receipts frozen (`freeze20.json`) |
| results commit (this one) | One score, verification, stress panel, archives, anatomy and lessons |

## Checks

| Check | Result |
|---|---|
| Synthetic mechanics (`test20.py`) | **33 tests PASS** (`test20.json`): cash identity, independent reconstruction, whole lots, ATM selection, cutoffs, HOLD/REPRICE retries, tranche exit, aggregate floor, cost cushion, restart mid-campaign, no-lookahead prefix invariance, cash translation |
| Engine parity (`parity20.json`) | **84 complete records equal** to the archived round-18 ledgers (all scenarios, both wallets, entry+1, sell+1). 14 old configurations × 3 cohorts run on engine20; 14 round-20 configurations with every new key off × 3 cohorts |
| Phase zero (`phase0-20.json`) | Path identity and counts only. The script asserts that no money field exists. Labels are fixed before scoring, and no cell was revised |
| Score | 236 configurations × 3 cohorts = **708 indexed ledgers**, 294 unique files (aliases by effective signature). Exit 0 |
| Financial reconstruction (`verify20.py`, `verification20.json`) | **PASS** on every unique file: 62,912 fee events, 308,133 marked paths and 588 wallet paths rebuilt independently (paise cash, inventory, fees, marks, round-20 allowance) |
| Fresh-process reruns | 64 records, byte-identical: the first, middle, last and highest-wallet cell per family and primary index |
| Screens re-derived | `evaluate20.evaluate` recomputed from the ledgers equals `results20.json`. **Nominees: none** |
| Registered stress panel (`stress20.json`) | **PASS**: 122 keys × 9 cases = 1,098 ledgers (585 unique), 28,702 fee events and 126,083 marks checked |
| Portable archives (`archive20.json`) | `ledgers20.zip` (294 files) and `stress20.zip` (585 files). `archive-probe20.json`: all 879 restored into an empty folder with exact hashes |

## Reproduce

Run these with `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B` in this folder:

```text
python -B test20.py --receipt
python -B run20.py parity
python -B phase20.py
python -B archive20.py restore      # recreate _local caches from the committed zips (no rescoring)
python -B verify20.py
python -B stress20.py
python -B report20.py
```

`run20.py score` is the registered scoring command. It refuses to run unless the frozen sources are committed and unchanged.

## Corrections and caveats (disclosed, none affects a result)

1. **Two phase-zero script defects, fixed before the freeze. No financial result existed at the time.**
   - The money guard flagged the mechanism name `REPRICE_ALLOWED20` because the name contains "price". The guard now skips mechanism-name keys.
   - The aggregate-arm probe first compared against a cached patched run, so its counts were wrong. The reference is now computed before patching.
   - The frozen `phase0-20.json` is the corrected run.
2. **One synthetic fixture was adjusted before the freeze.** The first aggregate-floor path rose past +100%, so the parent's target exited first. A slower path tests the floor.
3. **Activated-state counts for the EN210 floor cells** include campaigns that merely armed the floor, when their path had changed for another reason (the headroom controller). This puts 2 states where there are 1. No screen outcome changes: those cells fail support either way. For EN209 itself, arming without an exit leaves the path unchanged and is not counted.
4. **EN201's independent "paired" check** compares a smaller opening allowance with legacy ₹10,000 sessions, so it is negative by construction. The registered screen was kept. The continuous-wallet comparisons in LESSONS20 are the informative contrasts.
5. **The base (EN187:0012) was named from exposed round-18 results** and by the forwarded proposal. All history remains exposed: nothing here is out-of-sample.
6. **Limits:**
   - normalized 65/20 lots;
   - no dated lot, tick, freeze or fee evidence;
   - minute bars, so there is no queue position or subsecond timing;
   - one recorded depth expiry;
   - the adverse fill model is an assumption, not broker evidence;
   - capacity stresses do not bind at these sizes, which is not proof that real depth exists.
7. **No full engine test suite was run.** No runtime source changed. The runtime code atlas was not regenerated, because no runtime file or declaration changed.
