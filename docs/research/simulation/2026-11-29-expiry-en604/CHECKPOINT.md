# EN604–614 final checkpoint (resumed and completed, 2026-11-29)

State: **development and testing complete for every supported stage. No
successor qualifies. No external validator has run (validation pending).** No
process is running. Dev only; nothing pushed or deployed; Production, runtime
code and settings unchanged.

Read [REPORT.md](REPORT.md). Family status and file hashes:
[DELIVERY_MANIFEST.json](DELIVERY_MANIFEST.json). The owner-stop handovers are
history; [CHECKPOINT_MANIFEST.json](CHECKPOINT_MANIFEST.json) describes the
files **as they were at `ea1620ef`**, so later documents differ from it.

## Commits after the stop

`2cb196a8` causality, second reconstruction, analysis rules; `39a90e6f` EN604
repair and EN605 per-cue check; `e2bba4ec` EN607–609 attribution; `1727d0a1`
EN610; `84bf31cc` EN611; `bcc03b07` EN612/613; `d33d706f` EN614; then the final
report commit (find it with `git log`).

## Reproduce (from the Dev root, Git Bash)

`PYTHONPATH` must list the EN604 folder **first**: EN584 also has a
`test_study.py`.

```
R=C:/Users/Urveesh/Desktop/trading-sentinel; S=$R/docs/research/simulation
export PYTHONPATH="$S/2026-11-29-expiry-en604;$R;$S/2026-11-29-expiry-en584;$S/2026-11-29-expiry-en594;$S/2026-11-27-expiry-en486"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
PY="C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B -W error::RuntimeWarning"
$PY -m unittest docs.research.simulation.expiry_replay.test_entry_clock docs.research.simulation.expiry_replay.test_engine docs.research.simulation.expiry_replay.test_bars docs.research.simulation.expiry_replay.test_cp_underlying docs.research.simulation.expiry_replay.test_protection
for t in test_study.py test_follow614.py test_remaining.py; do $PY -m unittest discover -s docs/research/simulation/2026-11-29-expiry-en604 -p $t; done
D=docs/research/simulation/2026-11-29-expiry-en604
$PY $D/recompute604.py new-receipt.json      # about 1 minute, standard library
$PY $D/check_cross.py new-cross.json         # about 2.5 minutes
$PY $D/check_phase.py new-prefix.json
$PY $D/audit604_signals.py new-audit.json
$PY $D/phase_asof.py new-votes.json
$PY $D/remaining604.py gate new-gate.json    # also: alias, effects, null
```

Receipt names above are relative to the study folder; every writer is
create-only, so use new names. **Do not run** `money606.py run` or
`follow614.py run`: those scores exist. Keep `_local/` (the ledgers the checks
read).

Frozen: every file listed in `money-freeze.json` and `EN614-freeze.json`,
including the `.py` files present then. New work goes in new files.

## If a validator is run

Scope: results commits `5828933a 1778531f a49cc906 0d0982d2` and the commits
above; freezes `956b0d3b`, `460e0128`; totals in REPORT.md. Follow
`docs/agents/family-research/VALIDATOR.md`.

## Open, owner decisions only

SENSEX buy-price evidence (quotes), an EN610 intake program, the validator, and
the audit of older cache users. See REPORT.md.

## Boundaries

No download, export, provider, broker or messaging call, live or paper book,
push or deployment. Reserved NIFTY 2026-11-23 and SENSEX 2026-11-19 and the
sealed C1 cohort were not priced or rebuilt. S1 was not rescored. Other
sessions' uncommitted files were left alone.
