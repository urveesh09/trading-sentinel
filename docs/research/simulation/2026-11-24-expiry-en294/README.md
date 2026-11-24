# EN294–EN298 and corrected EN292 — completed Dev research

Start with [LESSONS28.md](LESSONS28.md). Full evidence:

- [RESULTS28.md](RESULTS28.md), [ANATOMY28.md](ANATOMY28.md), [COMPONENTS28.md](COMPONENTS28.md),
  [YEAR28.md](YEAR28.md), [OPPORTUNITY28.md](OPPORTUNITY28.md).
- [verification28.json](verification28.json), [wallet-audit28.json](wallet-audit28.json),
  [stress28.json](stress28.json), [archive28.json](archive28.json).
- [PLAN28.md](PLAN28.md), [freeze28.json](freeze28.json), [phase0-28.json](phase0-28.json).
- Earlier [round27 lessons](../2026-11-24-expiry-en279/LESSONS27.md).

Five learning families28 cells; full twelve-configuration LEASE_V2 scope correction plus its
matched reference. There are137 financial ledgers. All exposures remain historical development;
no strategy qualified, no live change. Physical archives/restore remain in ignored _local.

Reproduce with `C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`:

```text
python -B verify28.py
python -B report28.py
python -B supplement28.py
python -B wallet_audit28.py
```

`score` refuses a second run; `prepare` refuses an existing freeze. To review tests without
overwriting their archived receipt: `python -B -m unittest test28`. Ledger and input archives
are required; Git-only checkout does not include licensed/raw local data.

Local source freeze b12f92a5. No acquisition, Production/runtime/normal F&O edit, config or
migration, push, deployment or promotion. Shared documentation updates preserve others' dirty tails.
