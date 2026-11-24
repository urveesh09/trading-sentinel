# Verification and reproduction: EN261–EN273 (round 25)

**Scope.** Dev research only, on branch `codex/production-correction-hedge-p0`. There was no change to Production, runtime, normal F&O, configuration, broker, Telegram, providers or recorder exports. Nothing was pushed or deployed. Other agents' unstaged edits are preserved.

| Commit | Role |
|---|---|
| `5a40c35f` | The auditor's EN261–EN273 proposal |
| `5adecbf4` | Sources, registry, effective settings, parity / test / calibration / phase-zero receipts frozen (`freeze25.json`) |
| `a7669595` | One score: ledger index, results, reports, stress panel; `verify25b.py` |
| results write-up commit | Verification, lessons, documentation |

## Checks

| Check | Result |
|---|---|
| Parity (`parity25.json`) | **103/103 exact.**<br>• All-off engine25 reproduces complete archived round-24 records for B (EN251:0002), EN251:0008, P21, NO_ADD, NATIVE (E03.2), TREND_LEASE60, STREAM60 and EN246:0002, on every archived native and minute key, LEGACY and PROTECTED.<br>• Every family's identity cell (EN262 FILL/10%, EN263 0/0, EN265 JOINT_8, EN270 all-off, EN261 CANDLE/0, EN269 OLD_STATE) equals its base in money and tickets.<br>• Run twice; the second run was on the final source |
| Tests (`test25.json`) | **29 PASS.**<br>• Registry and grid counts.<br>• Exit ladder: pass-through, exit-level producers, the FILL anchor reproducing the inherited level, LOCK_OFF, hard stop never delayed.<br>• Warning: confirmation, recovery, stale quotes, emergency guard, missing σ, fixed delay.<br>• Boundary ratchet and damage confirmation; evidence classes and UNAVAILABLE reasons.<br>• Real-tape identity cells; limit never widening; retries consuming submissions; the one-lot add closing with the parent; cash identity; restart byte equality.<br>• **No-lookahead by future perturbation on real native and minute tapes** for nine and seven configurations |
| Calibration (`calibration25.json`) | Counts only: the EN267 random-veto shares |
| Phase zero (`phase0-25.json`) | Counts only, asserted free of money:<br>• activation, changed campaigns and aliases (289);<br>• EN270 INELIGIBLE (0 changed campaigns per component) |
| Score | 388 configurations → 2,155 ledgers; one run, 5 workers. EN261 HYBRID/QUOTE run on 17 Nov only (QUOTE_UNAVAILABLE elsewhere). EN270 not scored |
| Reconstruction (`verification25.json`) | **PASS on all 2,155 files.**<br>• Finance, fees, inventory, native clock and capacity, and marks rebuilt with round 24's separate code: 1,195,410 fee events and 11,659,779 marks.<br>• EN261 QUOTE fills re-walked from the recorder cache by individual shares.<br>• 435,886 wallet-days rebuilt with the round-21 controller.<br>• 182,517 separately coded round-25 rule rechecks: lock levels, limit formula, evidence classes, warning timings, thesis, premium and floor marks, checkpoints, common-premium signs, add size and reserve.<br>• Fresh-process reruns (first / middle / last cell of each family plus two references) all byte-identical |
| Stress (`stress25.json`) | Run once, after the score. 200 native rows (10 central cells × 20 scenarios × 3 days) and 50 minute rows |

## Two bugs found in the verifier itself

`verify25.py` is frozen, so both corrections live in `verify25b.py`. The failed logs are kept in `_local`. No score, ledger or screen changed.

1. `quote_finance` read `e['j']` on SELL events, which carry only the position id. It now maps pid → j as `verify24.finance` does.
2. `rules` asserted that no admitted EN267 event was OPPOSES. That is wrong for the RANDOM_VETO control, which vetoes at random by design. For that control the check is now that every admitted campaign starts at a master (B) event, plus the base checks.

## Reproduce

Run with `C:\Users\Urveesh\sentinel-ml-venv\Scripts\python.exe -B` in this folder:

```text
python -B make_engine25.py
python -B test25.py --receipt
python -B run25.py parity
python -B run25.py calibrate
python -B run25.py phase0
python -B run25.py score 5        # refuses unless frozen sources/receipts are committed and unchanged
python -B verify25b.py
python -B stress25.py
python -B evaluate25.py
python -B report25.py
```

## Caveats

1. **All of it is exposed history.** The three native days, the 197 NIFTY and 63 SENSEX afternoons, and B itself were selected from them.
2. **Ledgers are not committed.** They are in `_local/score25`, hash-indexed in `ledger-index25.json`; byte-identical fresh reruns are the reproducibility guarantee.
3. **The minute spread stress is inert.** The inherited minute fill model ignores `spread_stress24`; only the delay stresses act on minute tapes.
4. **Not implemented:**
   - EN261's pessimistic replenishment bound;
   - EN268's live remainder and acknowledgement races;
   - EN272's time-matched random control (an unmatched seeded control was used);
   - EN273's matched-total-premium control.
5. **Model limits:** normalized 65/20 lots; candle fills except EN261 QUOTE; the adverse fill model is an assumption.
