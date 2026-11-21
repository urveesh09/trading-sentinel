# EN161–EN170 implementation — frozen before score

80 candidate cells,250 matched controls and11 reference books (341 configs).
31 mechanics tests including80 synthetic family paths and1962 literal S/T/B1
reference arm-days pass. Raw arrays match the earlier frozen source manifest.
An initial selector-dispatch parity failure was corrected before freezing;
preparation14.json preserves it. No new candidate financial outcomes inspected.

freeze14.json binds source/data, effective rules, grid and checks.
freeze14-additional.json registers raw-array guard, independent marked-equity
checker and derived model-panel reconstruction before candidate scoring.
After committing sources, use sentinel-ml-venv Python -B guard14.py to score
once with checkpoints. Never delete score14-started.json or change thresholds.
Then run verify14.py,verify_marks14.py,verify_aux14.py and report14.py.

IMPL14.md states every control and implementation clarification. All data is
already studied. Minute prices/volume are proxies, not broker/queue fills.
No download/runtime/normal F&O/Production/registration/push/deployment changes.
Models keep100-state/30-day minimum; inadequate support is not fixed by tuning.
No strategy is promised profitable. Final anatomy/components/lessons follow.
