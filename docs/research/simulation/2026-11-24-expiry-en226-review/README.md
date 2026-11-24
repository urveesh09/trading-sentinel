# Round-21 review and next 15 expiry families

- [REVIEW22.md](REVIEW22.md): independent checks, exact admission funnel,
  seven 2026 campaign paths, interpretation corrections and primary research.
- [FAMILIES_EN226_EN240.md](FAMILIES_EN226_EN240.md): 15 complete family designs,
  97 proposed variations plus controls, implementation and evaluation contracts.
- [PLAN.md](PLAN.md): authorized scope and acceptance.
- `audit22.json`, `stress-audit22.json`, `diagnostics22.json`: reproducible audit
  receipts. These are reviews of already-scored ledgers, not new strategy scores.
- `checks22.json`, `manifest22.json`: local artifact and documentation checks.

Developer study: source `0e5ae036`, results `fe8db9f3`. Audit/design changes
are Dev only and committed locally when delivery records a commit. No push,
runtime/Production/normal-F&O change, provider call, download/export, broker,
Telegram, Docker, forward registration or deployment is included.

Reproduce in Dev (old receipts are never overwritten):

```powershell
& 'C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe' -B docs/research/simulation/2026-11-24-expiry-en226-review/audit22.py
& 'C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe' -B docs/research/simulation/2026-11-24-expiry-en226-review/check22.py
```

The first command re-runs 42 mechanics tests, financial/rule reconstruction on
all archives, six complete fresh record reproductions, the admission/path census
and stress checks. It reads already-bound local tapes; no provider acquisition.
The reused financial verifier plus separately authored event identity/year sums
are disclosed. The six fresh cases are not the developer's full 74-case rerun.
All 1,028 archive members were read/decompressed and hash-checked; this review
does not claim a second physical archive-restoration exercise.

All history is exposed. Neither a passing audit nor 97 untested proposals proves
profitable trading. No new strategy result is asserted.
