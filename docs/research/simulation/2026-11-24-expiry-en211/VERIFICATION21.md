# Verification and reproduction: EN211–EN225

**Scope.** This is Dev research only, on branch `codex/production-correction-hedge-p0`. There was no change to:
- runtime, Production or normal F&O;
- live capital or configuration;
- the broker, Telegram, data provider or Docker;
- any forward registration.

Nothing was deployed. Unrelated dirty files and other agents' unstaged doc edits are preserved.

## Chronology

| Commit | Role |
|---|---|
| `0e5ae036` | Source, registry, effective settings, data bindings and pre-score receipts frozen (`freeze21.json`) |
| results commit | One score, verification, stress panel, archives, anatomy and lessons |

## Checks

| Check | Result |
|---|---|
| Synthetic mechanics (`test21.py`) | **42 tests PASS** (`test21.json`). They cover: delay split; the four permission units; rescue (abandon, one fill, second rejection, fresh vs original limit, reversal, pause window, delay, entry window); thesis stop (futures, JOINT, premium alone never triggers, whole scope, reads, missing history); banking (split, controls, unconfirmed, one lot, reads); tail (deadline, failed proof, no re-buy); earned floor; EARLY-only target; initial limit; the PROTECTED floor and matched headroom; and, for 3 cells per family, cash identity with independent reconstruction, restart mid-campaign, no-lookahead and cash translation. A synthetic five-session book was also scored through `score_one` with every wallet rebuilt independently |
| Engine parity (`parity21.json`) | **102 records exactly equal**: 15 round-20 configurations × 3 cohorts on engine21; native E03.2 against the archived round-18 EN186:0001; 14 new-keys-off configurations against archived round-20 records; and **the split initial-only, add-only and joint delay arms against the other agent's independently wrapped delay records** (4 books × 3 arms) |
| Phase zero (`phase0-21.json`, `PHASE0-21.md`) | Counts only (asserted money-free). No cell is NOT_IDENTIFIED. Labels fixed before scoring |
| Packet census (`packets21.json`) | EN211 / EN219 **UNAVAILABLE**: packets for 2026-11-16 and 2026-11-17 only, outside the minute book |
| Rule rechecks before the freeze | `verify21.rules` and the round-20 cash reconstruction ran over every configuration on all real NIFTY and SENSEX sessions (zero delay, initial-only and add-only arms): 8,775 rule events, all consistent. No result was displayed |
| Score | 202 configurations × 4 cohorts = **808 indexed ledgers**, 344 unique files (aliases by effective signature), 261 s. Exit 0. **Nominees: none** |
| Financial reconstruction (`verify21.py`, `verification21.json`) | **PASS** on every unique file: 166,788 fee events, 643,051 marked paths, 688 wallet paths (including the PROTECTED floor state) and **30,108 round-21 rule rechecks** rebuilt from the tape. 74 fresh-process reruns byte-identical (first/middle/last/highest-wallet cell per family and primary index, plus three BOTH accounts). Screens re-derived equal `results21.json` |
| Registered stress panel (`stress21.json`) | **PASS**: 148 keys × 9 cases = 1,332 ledgers (684 unique); 42,576 fee events, 149,964 marks, 9,587 rule rechecks |
| Portable archives (`archive21.json`) | `ledgers21.zip` (344 files) and `stress21.zip` (684 files); `archive-probe21.json`: all 1,028 restored into an empty folder with exact hashes |

## Reproduce

Run these with `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B` in this folder:

```text
python -B test21.py --receipt
python -B run21.py parity
python -B phase21.py
python -B packets21.py
python -B archive21.py restore      # recreate _local caches from the committed zips (no rescoring)
python -B verify21.py
python -B stress21.py
python -B regime21.py
python -B report21.py
```

`run21.py score` is the registered scoring command. It refuses to run unless the frozen sources are committed and unchanged.

## Caveats

1. **All history is exposed.**
   - The parent (EN202:0001) was named from round-20 results.
   - My EN221 (earned floor) was motivated by the exposed 2026 anatomy: all 7 NIFTY 2026 campaigns lost, 3 after a positive peak.
   - My EN223 (limit tolerance) was motivated by the exposed delay anatomy.
   - Nothing here is out-of-sample.
2. **EN213 is limited by data.** The initial delay rejects only 11 NIFTY orders, so its support floor cannot be met.
3. **EN218's ratchet only acts in the continuous wallet.** Independent sessions see only the opening allowance.
4. **Model limits:**
   - normalized 65/20 lots;
   - minute bars, so there is no queue position;
   - the adverse fill model is an assumption, not broker evidence;
   - capacity stresses do not bind at these sizes, which is not proof of depth.
5. **Two post-score observations, not defects.**
   - At the ₹2,500 add cap, ATM adds failed to buy one lot in 19 of 35 attempts (diagnostic rerun, no rescoring).
   - EN224's +200% ordinary-fill wallet hit the permanent legacy halt on 2024-03-07.
6. **No full engine test suite was run.** No runtime source changed, so the code atlas is unchanged.
