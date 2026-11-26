# Reproduction and status

Working copy is `C:/Users/Urveesh/Desktop/trading-sentinel`. Research Python is `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B` with the versions in the executable freeze. Importing the ancestor disables Python network connections within the replay process. The Dev input exports were opened read-only. All raw output is under the ignored `_local` paths. None of the commands below requires a live service or provider.

| Lane | Execution | Freeze or checks |
|---|---|---|
| Core source replay | `test37.py`, `run37.py preflight 4`, `run37.py prepare`, `run37.py score 6`, `verify37.py` | `127fb02a`. Counts first, eight mechanics checks, 351 unique ledgers and 101 aliases. |
| Earlier policy corrections | `repair_audit37.py prepare`, `repair_audit37.py score` | `28910bf3`. Actual dispatcher and complete historical original-record parity. |
| Volume and fixed existing books | `volume37.py preflight`, `volume37.py score`, `book37.py preflight`, `book37.py score` | `379470e8`. Dated futures input joins, reference/control checks and exact order reconciliation. |
| Morning | `morning37.py preflight`, `morning37.py score` | `24bffc29`. Complete pre-13:00 coverage, chronological prefix fixture and reconciled monetary records. |
| Labels and models | `label37.py prepare`, `forecast37.py prepare`, `label37.py label 6`, `forecast_batch37.py 5` | First freeze `49c4b288`, serializer v2 `c2183a8d`, batch wrapper `5a51470c`. |
| Option residual and comparator parity | `residual37.py prepare`, `residual37.py score`, `reference37.py` | `f4610af7`. Per-date source support, prefix tests and exact reference receipts. |
| Supplemental stress | `stress37.py 4`, `evidence37.py audit`, `evidence37.py opportunity`, `evidence37.py support` | `5a51470c`. Discounted mark reconstruction, doubled synthetic spread, funded full-premium loss bound, and support evidence. |
| Shared account | `portfolio37.py preflight`, `portfolio37.py score` | First freeze `e99f1831`, parent-add recovery `cc0a9411`. Exact B sample parity, restart and same-day payoff perturbation fixtures. |
| Older bank semantics | `bank_check37.py` | 44 exact archived minute books, 16,907 reviews and 879 model-driven bank decisions across repeated paths. Native second checks are outside scope. |
| Deliverables | `evidence37.py archive`, `report37.py`, `family_commits37.py` | Final content hashes, restore receipt and individual family outcomes. |

Each freeze was committed before its monetary score. The core adapter's first mechanics run identified an incorrect V0 context string and two canonical serialization comparisons. These were corrected before the core freeze. The first label run exited 1 on the inherited NumPy eight-feature array. The v2 freeze corrected the conversion and exercised the full gzip writer. The v2 serial forecast was stopped for runtime and complete atomic prediction files were reused in the batch run. The first portfolio score exited 1 on auxiliary quota inspection in a parent-only paid-add view. The v2 freeze corrected that branch and added the missing callback fixture before the final score.

This run uses a minute model with the recorded lot normalizations, existing fee model, selected two-minute purchase expiry and named execution proxies. A missing option row can consume one of the two purchase observation slots. The core engine's existing maximum of six buy submissions bounds each standalone day. Full reachable-state model reconstruction, official dated trade-master/tariff verification, exchange queues, complete control ablations and statistical false-alarm/power calibration remain open research. No configuration, migration, provider request, live order, push or deployment occurred. The final local commit is the commit adding `REPORT.md`.
