# EN584–593 tester checkpoint

All ten registered stages have a disposition. Read [REPORT](REPORT.md)
first. The owner waived external result validation, and the work was
developed and checked directly in Dev.

| Commit | Work |
| --- | --- |
| `6b5fbca4` | Owner's accepted family proposal |
| `596a96e3` | Shared engine protection of C1, reserved dates and cached identities |
| `3fa90229` | EN584 monetary freeze and prospective scoreboard freeze |
| `1fe1e36a` | EN584 matched benchmark, reused references |
| `2a73817a` | EN585 funnel and native witness receipts |
| `3559d8e7` | EN586 support and both conditional pricing contracts frozen |
| `0fedd661` | EN586 EARLY-only normalized and native M results |
| `908c65ae` | EN587 support decision |
| `7c9eba83` | EN588–593 eligibility and integration decisions |

The final delivery commit contains the verification and report. Dev branch
`codex/production-correction-hedge-p0`. Production identity was
`55b5e9422d0262091719042daf4a72dbe9c94d6c`. There were no tracked changes
there. Research-only settings. No migrations, runtime changes, acquisition,
push or deployment. Prior working changes in the shared guide tails were
preserved and verified with `stage_docs574.py`.

## Reproduction

From the Dev root use Python 3.11.9 / NumPy 1.26.4. Set the repository
root and study directory on PYTHONPATH if running the fixture tests.
Keep immutable primary results and create new files for audit reruns.

```powershell
$p = 'C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe'
$s = 'docs/research/simulation/2026-11-29-expiry-en584'
$m = 'docs.research.simulation.expiry_replay'
$env:PYTHONPATH = (Get-Location).Path + ';' + (Resolve-Path $s).Path
$env:OPENBLAS_NUM_THREADS = '1'
& $p -B -W error::RuntimeWarning -m unittest "$m.test_engine" "$m.test_bars" "$m.test_cp_underlying" "$m.test_protection" test_study test_attribution
& $p -B -W error::RuntimeWarning -m "$m.parity"
& $p -B -W error::RuntimeWarning -m "$m.raw_parity"
& $p -B -W error::RuntimeWarning "$s/verify_delivery.py"
```

Preflight wrote `source-counts.json` using `preflight.py <output>`.
`benchmark.py count/freeze/run` produced the matchable minutes and 76
audited NIFTY full-day scenario files in `_local/benchmark-books`.
`benchmark_report.py` reconciled and summarized them. Keep the sidecars in
`_local/benchmark-minute` as one input copy per date. `attribution.py`
produced the dedicated local clock ledger and EN587 witness receipt.
`gate_reports.py 585/586/587` produced the compact copies. `sleeves.py
freeze/run` produced `_local/sleeve-books` and `_local/sleeve-native`,
bound by EN586 results. They are readable again under the same freeze
without repricing. `inventory.py` used only metadata for the last five
source/route gates. See the [verification](verification.json) for audited
coverage and exact M same-purchase comparisons.

Scores depend on those retained, hash-bound local files and the original
Dev archives. The 33 C1 dates formerly in the NIFTY common calendar were
excluded. Preparation never loaded the old whole-calendar pickle. Earlier
lookbacks were recovered only after twenty exposed covered sessions.
Other admitted dates use preexisting EARLY thesis artifacts with explicit
partial reconstruction. No output extends the operational E03.2 identity.

## Forward status

The executable scoreboard freeze was first committed on IST 2026-11-29.
No forward outcome exists in this delivery. New audited completed receipts
can be evaluated with `forward.py report <roster.json> <new-result.json>`,
bound to the original sources in the freeze. This is an offline intake
and aggregation path. Each date needs actual market evidence and a
separately audited Q or M replay before entry. The smoke test exercised the
empty roster and commencement cutoff.

EN593 has no qualifying auxiliary. S1's previously registered closure
stands. Any possible future matched LATE-only, native premium-damage or
received information work needs the preregistered support. Never treat the
76 exposed dates as fresh prospective observations.
