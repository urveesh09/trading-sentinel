# EN136-EN145: completed round12

Start with [LESSONS12.md](LESSONS12.md), [ANATOMY12.md](ANATOMY12.md), then
[STATUS12.md](STATUS12.md). No strategy qualifies; no Production change.

Original freeze:fde5939d. Recovery:b82d68b7. Counter correction:ab8a7ac1.
Interrupted original computation was explicitly recovered with unchanged policy
rules. Original and two corrected evaluation views are retained, not erased.

## Evidence and corrections

All cells:ANATOMY12-tables.md. Components:COMPONENTS12.md/components12.json.
Years/quarters:quarterly12.json. Final checks:evaluation12-v2.json.
Correct native E03.2/EN55 wallets:native-reference-wallets12.json. The four raw
native wallet columns in results12.json ignore brakes and are invalid; final
human tables use the correction. FINAL_AUDIT12.md explains all source findings.
SENSEX transport:transport12.json, including expected/failed coverage dates.

Lossless ledgers:anatomy12.json.gz and controller-postfit12.json.gz.
Index:ledger-index12.json; integrity:archive12.json and final-files12.json.
Private sealed input databases and prepared cache remain outside Git. Use the
same pinned Python/numpy and original sealed databases plus the provided ZIP;
freeze12.json requires their exact hashes. Restoring a cache under a different
runtime is not guaranteed byte-identical. No provider API is needed.

## Verification without scoring again

From this folder using C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B:

```
python -B restore_records12.py
python -B -m unittest test12 test_recovery12 test_counter12
python -B verify_recovery12.py
python -B verify_postfit_cells12.py
python -B post_audit12.py
```

Restore needs enough RAM for one decompressed archive. It reconstructs ignored
checkpoint blobs/state; their checksums must match. Input cache/DBs must already
match freeze12.json. Do not run prepare, score, recovery score, evaluate or
transport again, remove start markers, or overwrite old freezes. The first
verifier/transport failures are retained as receipts; the completed verifier
is verify_recovery12.py and transport adapter is transport12_v2.py.

Reports can be regenerated with report_recovery12.py then render_final12.py;
the latter supplies final counter and corrected native-wallet interpretation.
No new strategy, threshold, live paper scheduler or forward registration was
promoted. Passing mechanics does not qualify profitable execution.
