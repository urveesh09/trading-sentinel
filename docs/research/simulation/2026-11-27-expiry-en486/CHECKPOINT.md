# EN486–EN500 checkpoint

Dev `C:/Users/Urveesh/Desktop/trading-sentinel`, branch
`codex/production-correction-hedge-p0`. Proposal `200a787a`. Production HEAD
`55b5e9422d0262091719042daf4a72dbe9c94d6c` checked separately.
Local commits, no external deployment or market-data acquisition.

Read [PLAN.md](PLAN.md), [REPORT.md](REPORT.md), and [delivery44.json](delivery44.json)
first. The delivery index records the disposition and commit of every family.
Each implementation freeze precedes financial score. The two initial rejected
runs for EN487 and EN490 have separate recovery notes and commit-bound
replacement freezes. Neither changed the frozen policy or tested thresholds.

Run from this directory with
`C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B -W error::RuntimeWarning`,
setting `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1`. The native CSV audit
also works with system Python. Use `python scripts/build_system_code_atlas.py`
from Dev root and the existing `doc_cycle37.py stage/verify` in
`2026-11-26-expiry-en381/_local` for new commits to preserve unrelated guide tails.

| Stage | Accepted score command |
|---|---|
| EN486 | `native44.py audit` |
| EN487 | `recorded44.py score` |
| EN488 | `economic44.py score INDEX SOURCE` |
| EN489, EN491 | `intent44.py score intent INDEX SOURCE` or `intent44.py score route INDEX SOURCE` |
| EN490 | `inference44.py score` |
| EN492 | `quote44.py score` |
| EN493 | `portfolio44.py score INDEX` |
| EN494 | `learning44.py score` |
| EN495–499 | `feasibility44.py` |
| Delivery | `verify44.py verify` |

Only NIFTY and SENSEX were in scope. EN489 scores B and P21. EN488 and EN491
also include L. EN493 uses registered pair order and one independent wallet per
instrument. No production simulator or broker actions are implied.

`verification44.json` binds 22 logical raw ledgers to their SHA-256 hashes.
They are normally kept in `_local` as JSON plus a content-addressed recovery
archive `_local/round44-evidence.zip`. To restore a missing ledger, extract the
member named `<digest>.json` to the exact logical filename in its
`raw_members` map, verify the bytes, then run `verify44.py verify`. Market
data and packet files are retained in their preceding research folders and
the already existing offline TR01 export; they were never recopied.

All fifteen family result commits are complete. The research runs have ended.
The latest accepted reports are indexed in `delivery44.json`. The next
operation is verification after checkout, not re-opening the retired work.
