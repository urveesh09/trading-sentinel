# Next fifteen expiry families — EN299–EN313

**Status: proposal and read-only forensic review, not implemented/scored strategies.**

Start with [FINDINGS29.md](FINDINGS29.md), then [FAMILIES29.md](FAMILIES29.md) and the mandatory
[PROTOCOL29.md](PROTOCOL29.md). [family-grids29.json](family-grids29.json) gives every bounded
primary variation and stable ID; controls are additional. [SOURCES29.md](SOURCES29.md) explains
which primary research informed the hypotheses and its limits. [PLAN29.md](PLAN29.md) records scope.

The central finding is not that losses alone consume an enormous 2026 gain. L's adverse 2026
winning campaigns total 5,500.72 and losing campaigns -1,148.81. Under ordinary fills the net is
1,994.49, with more losing campaigns admitted. Simply deleting these losses cannot yield 30,000.
The new families separate opportunity access, conditional entry/exit, paid exposure and capital
survival. The 0.5R add also has an ordinary continuous-wallet weakness omitted from the previous
headline; see FINDINGS29 before using it as a parent.

Reproduce the archive attribution and proposal artifacts in Dev with:

```powershell
& C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B docs/research/simulation/2026-11-24-expiry-en299-proposal/forensics29.py
& C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B docs/research/simulation/2026-11-24-expiry-en299-proposal/build_proposal29.py
& C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B docs/research/simulation/2026-11-24-expiry-en299-proposal/validate29.py
```

These commands do not score new trading policies or acquire data. The attribution needs existing
local, hash-indexed round27/28 archives and frozen research dependencies. Missing evidence fails;
it is not re-created by a network request. Its current-HEAD metadata naturally changes after a
documentation commit; its financial and funnel payloads should remain identical.

validation29.json records proposal consistency and artifact hashes, not a profitable strategy
test. No full application test suite is warranted or claimed for these isolated research docs
and read-only helpers. Before actual implementation, follow the phase-zero, parity, source freeze,
independent ledger, stress, archive restoration and prospective-evidence requirements in PROTOCOL29.

Dev only. No Production edits, deployment, push, runtime/configuration changes, migrations,
downloads, recorder exports, brokerage calls or Telegram deliveries. E03.2, P21, L and normal F&O
remain unchanged. The branch's other unpublished commits are not implicitly authorized for push.
