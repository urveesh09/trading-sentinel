# EN501–EN515 checkpoint

Dev path C:/Users/Urveesh/Desktop/trading-sentinel. Branch
codex/production-correction-hedge-p0. Proposal da56f407. Production
read-only Git identity 55b5e9422d0262091719042daf4a72dbe9c94d6c.
No push, deploy, new recorder export, acquisition, broker execution,
runtime source/configuration change, or migration.

Read PLAN.md, REPORT.md, TESTING.md, DISPOSITIONS.md, and delivery45.json.
Reopen AGENTS.md and the four root guides if resuming further work.
Follow the Sentinel trading simulation skill. The current result commits
are indexed by exact hash in delivery45.json. Four tested-family results
are complete, with no active processes or pending market tests in this
slice. EN515 nominated zero policies.

This folder uses Python 3.11.9 at
C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe with -B
-W error::RuntimeWarning. Set OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1.
Run the commands from [TESTING.md](TESTING.md). Accepted score stages
and commit identities are held in evidence-freeze.json (29e904ba),
economics-v2-freeze.json (84f5e1b6), opportunity-v2-freeze.json (1c8e5481),
and mechanism-freeze.json (1e06f76b). Earlier economics/opportunity freezes
are retained for history. The verifier uses only the accepted stages.
The non-scoring namespace correction and tighter attribution are traceable
to their individual freeze commits.

The opportunity ZIP is _local/round45-opportunity.zip. The manifest binds
its SHA-256, and the two per-index compact receipts bind member names and
content hashes. Restore the unmodified ZIP from existing local study
evidence. If only the expanded minute opportunity files remain, archive
them in the order NIFTY and then SENSEX. A reconstructed ZIP can have a
different container hash due to file timestamps, so preserve the original
or verify members separately without overwriting the committed provenance.
The received opportunity receipt is tracked directly. Round 44 source and
raw evidence directories, the retained November SQLite, original TR01
metadata and hash-bound NPZ inputs were reused in place.

After the delivery commit, run python verify45.py verify from this folder.
Preserve unrelated Dev work. Stage only exact paths and the new doc prefix
through the helper in ../2026-11-26-expiry-en381/_local/doc_cycle37.py.
If a later turn provides fresh evidence, treat it as a new feasibility
decision. The current plan does not open a follow-on family grid.
