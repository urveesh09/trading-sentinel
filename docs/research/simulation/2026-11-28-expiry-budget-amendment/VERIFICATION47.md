# Verification and implementation limits

Baseline c67cefae; Dev only. The previous thirty-family sealed proposal and
all earlier sources/results remain unchanged. No full trading-family scoring
or runtime engine suite was run for this amendment.

* `python -B -m unittest test_contracts47 -v`: exit 0, 14 tests pass.
  A synthetic 65-unit contract at a 60-rupee ceiling funds two lots with a
  declared total reserve of 7,870.80. A seven-rupee ceiling funds twenty lots
  under the test's explicit fee/capacity envelope, reserve 9,595.60. These are
  mechanics fixtures, not historical trades or verified actual tariffs.
* The tests check remaining cash, committed losses/open/pending exposure,
  shared initial/add allowance, fees, whole lots, capacity, invalid numbers,
  explicit fractional allocation, smaller wallets, and no permanent floor.
  Clock tests cover one-second cadence, shifted polls, late coalescing,
  persisted restart state and backward-clock rejection.
* `inventory47.py`: exit 0. Independently verifies two retained Dev SQLite
  SHA-256 values, then uses read-only aggregate row/time queries. It reads
  no new reserved OHLC prices or returns and makes no provider call.
* `registry47.py`: exit 0. Thirty existing amended families plus seven new
  families, max 111 primary contrasts, all proposed/unscored. Fixed candidate
  ticket cap and permanent floor are null; historical controls are separate.

Request-complete expiry cases: NIFTY 2026-11-03, 11-09, 11-17, 11-23;
SENSEX 2026-11-05 and 11-19. Partial: NIFTY 2026-10-27, SENSEX 2026-11-12.
SENSEX November 23 records options expiring November 26 and is not a same-day
expiry case. The old November 9 snapshot is partial; the newer version has
completed requests. Both receipts are preserved. Completed requests do not
establish gap-free seconds, a full tradable chooser or executable depth.

The standalone allocator does not reserve money transactionally by itself.
Its caller must use one authoritative serialized risk/cash ledger, valid fee
envelopes and evidence capacity. P21 cap removal is not complete in the replay
engine until EN547 consumer tests and the full adapter are implemented. The
helper's correct calculations do not prove real broker risk or profitability.

Some exploratory file navigation found nonexistent data34 and an overbroad
minified JSON search; no evidence or strategy changed. Correct files were
located explicitly, parsed structurally and then checksum-verified.

Validate the final package with `python -B validate47.py`; first seal uses
`--seal`. Regenerate the root code atlas and verify no unintended diff. Stage
the four root guide prefixes with the existing doc_cycle37 helper, commit only
this amendment and verify prefix/tail integrity immediately afterward. Preserve
all other agents' dirty Dev work. No push, deployment, config/migration,
Production, normal-F&O, acquisition-workspace or recorder change.
