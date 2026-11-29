# EN604–613 implementation checkpoint

Read AMENDMENT_A1.md: expiry **afternoons**, 13:00–15:00 entries. Morning
and midday expansion is removed. Parents remain comparison controls.
EN604 bounded cache audit and EN605 causal counts completed.52 engine and
13 study tests pass; default24-book/256-order and401-chunk/158,831-packet
parities pass. NIFTY PHASE2 has8 actionable cues on5 dates. Expanded SENSEX
CROSS has121 cues on57 dates; old source1250 has7/6, parity on63 dates.
No new money score. Next: complete monetary harness parity, commit the
immutable EN606–609 financial freeze, run once and reconcile.

Harness parity completed:1,216 EN584 books/800 orders identical. Monetary
counts and money-freeze.json are written, including source, scientific
runtime, dated snapshots, raw underlying hash, admission settings and all
sixteen fee/fill scenarios. No active process or new profit at this checkpoint.
Commit the freeze before run. Do not edit its files during scoring.

Next commands (Dev root, ML Python with -B):

```
money606.py run NIFTY
money606.py run SENSEX
money606.py merge
verify604.py verification-money.json
```

Scripts are in this study directory. Each batch creates only new files;
do not rescore existing book members. No provider or Production action.

Use `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe` with `-B`.
Shared engine: docs/research/simulation/expiry_replay. Exact old code/data
identities and newer owner steering must be checked before resuming.
