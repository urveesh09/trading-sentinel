# Verification and reproduction: EN299–EN313 (round 29)

Dev only, on branch `codex/production-correction-hedge-p0`. There was no change to Production, runtime, normal F&O, configuration, broker, provider or recorder. Nothing was pushed or deployed. Other agents' unstaged edits are preserved (diff counts 72 / 81 / 64 unchanged).

| Commit | Role |
|---|---|
| `629a6d4b` | Proposal |
| `0dcebf75` | First freeze. Its score attempt aborted on a mechanics bug before any ledger was read (IMPL29, Amendment 29b) |
| `ffb598a5` | Freeze 29b: the fix, a regression test, all receipts rerun |
| results commit | Ledger index, verification, stress, evaluation, reports, lessons |

| Check | Result |
|---|---|
| Parity (`parity29.json`) | **62/62.** 36 archived reference ledgers reproduced byte for byte through engine29:<br>• L, C, C h1, A 0.25 / 0.5, HALF, ALL, P21, S60L;<br>• three LEASE_V2 portfolios;<br>• EN293 PROTECTED 2,500 / 5,000 and LEGACY 5,000;<br>• all on NIFTY / SENSEX / BOTH where archived.<br>26 identity checks money-exact, including add29 ≡ `hooks25.add` (EN311:0002 = EN302:0006) |
| Tests (`test29.json`) | **21 PASS:**<br>• engine29 all-off equals engine27 on complete records;<br>• no lookahead under future-tape perturbation, all 15 families;<br>• restart equality at every state transition;<br>• concurrency ≤ 2 and ≤ 1 per stream, with depth consumed once;<br>• the quota and the single account;<br>• retained TTL and frozen limit, plus the regression test across all scenarios and delay arms;<br>• scout cap, lease and promotion;<br>• EN87's OI series hash-identical on all 197 days;<br>• bank, hold and satellite rules; the sunk-cost bound;<br>• the planned gate at one lot equals archived `pays`;<br>• the send check inert at zero delay and active under delay;<br>• V2 sizing;<br>• controller α = 1 equals PROTECTED, and the floor is monotone;<br>• gap through the stop, missing bids, exit priority |
| Calibration / phase zero | Counts only, asserted free of money (random-control rates; plans, campaigns, changed dates, stage counts, maximum concurrency) |
| Score | 345 ledgers, one run from freeze 29b |
| Reconstruction (`verification29.json`) | **PASS on all 345 files:**<br>• 153,543 fee events and 621,934 marks rebuilt with separate code;<br>• 148,007 bar-contract depth checks;<br>• 503,150 day reconstructions;<br>• 137,193 separately coded rule checks (independent CUSUM, noise, direction and OLS);<br>• 1,002 wallet paths / 143,119 wallet days, with a separate integer controller including α;<br>• 35 fresh-process reruns, byte-identical |
| Pre-freeze verifier dry run | 10,231 rule checks on every configuration (no money printed), so the frozen verifier needed no correction |
| Stress (`stress29.json`) | 472 rows (entry +1/+2, sell +1, joint, spread ×1/×2, participation 10%, no-exit) for the 15 central cells and their comparators; 434 restart checks on funded days |
| Archive (`archive29.json`) | All 345 ledgers zipped and restored byte-identically |

## Reproduce

Run with `C:\Users\Urveesh\sentinel-ml-venv\Scripts\python.exe -B` in this folder:

```text
make_engine29.py
run29.py parity
test29.py --receipt
run29.py calibrate
run29.py counts
run29.py prepare
run29.py score
verify29.py
stress29.py
evaluate29.py
report29.py
```

`score` refuses a second run and `prepare` refuses an existing freeze.

## Caveats

1. **Exposed history.** Every date is exposed history, and the families were designed after rounds 27–28.
2. **Minute proxy only.** There is no quote-lifecycle evidence: no recorder export was authorized, and the one exported depth day has no L trade. Partial fills and cancel races are not representable.
3. **Normalized contracts.** Lot sizes and fees use the research convention; the adverse and ordinary fill models are assumptions.
4. **Pre-freeze exposure.** A smoke run displayed 12 adverse NIFTY totals (IMPL29). No rule changed afterwards.
5. **EN307's reading** reuses the frozen EN87 function inside the verifier rather than an independent second implementation.
