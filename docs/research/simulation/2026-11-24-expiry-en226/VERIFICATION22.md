# Verification and reproduction: EN226–EN240 (round 22)

**Scope.** Dev research only, on branch `codex/production-correction-hedge-p0`. There was no change to Production, runtime, normal F&O, capital, configuration, broker, Telegram, providers, recorder exports or forward registrations. Nothing was pushed or deployed. Other agents' unstaged edits are preserved.

## Chronology

| Commit | Role |
|---|---|
| `b57a1c7f` | Auditor's review and the EN226–EN240 design |
| `f3b7d17a` | Sources, registry, effective settings, calibration and pre-score receipts frozen (`freeze22.json`) |
| `90d527dd` | One score: results, model receipt, summaries, anatomy tables |
| results write-up commit | Verification, lessons, documentation |

## Checks

| Check | Result |
|---|---|
| Parity (`parity22.json`) | **57/57 exact.** All 14 round-21 configurations on NIFTY, SENSEX and BOTH, scored by engine22 with round-22 keys OFF, equal the archived round-21 records completely (all scenarios, both wallets, all four delay arms). The keys-off references (P21, NO_ADD, NATIVE) equal their round-21 records, and EN187 equals round 18. EN226:0003 (raw parent directions, original picker at 2,500) reproduces NO_ADD's tickets and money exactly; its mark list adds only cash-constant rows on extra raw-signal bars, so every archived mark row is present. The money-free generator check reproduces data18's contract, limit and meta on all 52 cached plans (72 raw signals). Parity caught two bugs in my own new code before the freeze: a delay-arm sharing error for books with additions, and a key-order comparison bug |
| Tests (`test22.json`) | **33 PASS.** They cover registry and contract; template binding; noise excluding the current change; CUSUM first crossing, reset and refractory; momentum control; breakout acceptance, rejection and extension; reversal evidence; directional-change timing; router hysteresis; OI measures; persistence; **no-lookahead on real tapes by truncation**; all pickers; the original picker against the cache; horizon / swing / hold / hard-flat exits; restart mid-campaign; stream slot and reserve rules; zero-lot add stages; new streams never adding; ridge and quantile fits; batch boundaries; cash identity on real tapes; a wallet rebuild |
| Calibration (`calibration22.json`) | Money-free, first 60 sessions of each index:<br>• momentum thresholds matched to CUSUM counts (central NIFTY 300 = 300);<br>• OI medians from 287 NIFTY union episodes (E03 from only 10);<br>• context weights at only **5 NIFTY / 4 SENSEX** parent add moments (thin) |
| Phase zero (`phase0-22.json`, `PHASE0-22.md`) | Counts only (asserted money-free). Labels fixed before scoring |
| Score | 254 configurations × 3 cohorts = 762 indexed ledgers (747 unique), 725 s, 4 workers. **Nominees: none** |
| Learned models (`models22.json`) | Trained at score time:<br>• labels: 1,528 of 1,612 NIFTY rows and 482 of 508 SENSEX rows;<br>• hold states: 8,559 NIFTY and 2,451 SENSEX;<br>• 48 fits;<br>• refit every 10 sessions after a 60-session warm-up |
| Reconstruction (`verification22.json`) | **PASS** on every unique file. 1,328,374 fee events, 7,531,936 marks and 1,494 wallets were rebuilt from the tape. 6,578 round-21 rule rechecks. **518,038 round-22 rule rechecks** with separately written signal code: CUSUM, breakout acceptance and directional-change admissions; horizon, swing and hold exits; nearest-ATM picks; add sizes; stream rules. **42 fresh-process reruns byte-identical** (first, middle and last cell per family, plus BOTH and SENSEX samples). Screens re-derived equal `results22.json` |

## A verifier bug, found and fixed

The first verification run stopped on 2024-10-10.

`verify22.hold_recheck` looked up the saved model receipt with integer batch keys, while `models22.json` stores them as strings, so it always saw "no model". It also passed trimmed ledger groups, which store the anchor position by id.

Because `verify22.py` is frozen, it is untouched. `verify22b.py` replaces only that function (documented in its header), and the full verification was rerun with it. **No score, ledger or screen changed.**

## Reproduce

Run with `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B` in this folder:

```text
python -B test22.py --receipt
python -B run22.py parity
python -B run22.py calibrate      # money-free; rewrites calibration22.json
python -B phase22.py
python -B run22.py score          # refuses unless the frozen sources are committed and unchanged
python -B verify22b.py
python -B report22.py
```

## Caveats

1. **All history is exposed.** The parent and the tested ideas come from earlier rounds on the same 2023–2026 sessions.
2. **The ledgers are not committed.** The 747 files (443 MB) are in `_local/score22`, hash-indexed in `ledger-index22.json`; byte-identical fresh reruns are the reproducibility guarantee.
3. **Learned SENSEX cells have 3 test sessions** (SUPPORT_LIMITED). EN231 on SENSEX is NOT_TESTABLE (no OI).
4. **Not reimplemented:** the older range-midpoint control (EN230) and the "original frozen OI coding" control (EN231). EN236 / EN237 have no packets.
5. **Continuous wallets of the high-frequency books are not informative.** They hit the legacy permanent ₹4,000-drawdown halt within weeks (halted on 190–250 of 260 days). Independent sessions are the informative view.
6. **Model limits:**
   - normalized 65/20 lots;
   - minute bars;
   - the adverse fill model is an assumption, not broker evidence;
   - no stress panel this round;
   - no full runtime test suite (no runtime source changed, so the atlas is unchanged).
