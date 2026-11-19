# EN136â€“EN145 â€” implemented November19, frozen before score

The original proposal is docs/EXPIRY_RESEARCH_EN136_EN145.md; IMPL12.md binds
implementation resolutions and source gates. STATUS12.md gives actual progress.
124 cells,432 controls,6 references;33 tests and2553 archived daily checks pass.

Commands in this folder with the pinned sentinel-ml-venv Python, -B:

- run12.py prepare: already complete; never overwrite the final freeze.
- run12.py score: only after the freeze commit, once, with start marker retained.
- verify12.py: fresh-process ledgers/cashflows/wallets/sample reruns/nomination.
- run12.py transport: fixed price-only SENSEX controls, once after score.
- render12.py: reports only, no new scoring.

Private _local evidence stays untracked. The supplied ZIP and its checksum
receipt reconstruct the sealed request12 database; the two historical sealed
reference databases must also be present. No external providers, credentials,
Docker, Telegram, runtime books or Production are used. All fills are models.
