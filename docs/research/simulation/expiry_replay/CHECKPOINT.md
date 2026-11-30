# Shared expiry replay handover

## Extension 2026-11-30: late calendar and cash settlement (EN636)

Opt-in additions, see the README section of the same name: `Calendar.late_expiry`,
`Settlement`, `BarSession.settlement`, `Tariff.exercise_rate/exercise_fixed`,
`Tariff.exercise`, `BarRules.cash_settle/one_position`, `settlement_order`,
`check_settlement` and `test_settlement.py`.

Verified in Dev (Python 3.11.9, NumPy 1.26.4; tester checks, **no validator verdict**;
the owner asked for no validator on this run):

* `unittest test_engine test_bars test_cp_underlying test_decision_open test_entry_clock
  test_protection test_settlement`: 76 OK (58 before, 18 new).
* Quote parity 24 books / 256 orders and raw parity 401 chunks / 158,831 packets pass.
* Default identity: the HEAD engine and the new one run on 24 real archived EN564 one-second
  sessions (the 50 with an index stream, every second) with two settings each:
  48 books, 144 orders, every book JSON identical and both audited.
* Freezes made before this change bind the old engine file hashes; verify those studies
  from their own commits.

## EN584 protected inputs

`protection.py` and `protected-sessions.json` lock the 52 C1 dates and the two
reserved date/index pairs. The registry binds both C1 snapshot formats and
their 52 retained native counterparts using only existing manifest metadata.
Freeze, Q/S/Parity tape and SQL snapshot entrypoints guard before decoding.
Prior executable freezes still bind their original package. A separate
authorization and executable change are required to open an existing seal.

Self-verification in Dev with Python 3.11.9 and NumPy 1.26.4: 47 engine tests
including five protection cases, 24 prior Q books and 256 orders matched, and
401 raw chunks / 158,831 packets matched. No market outcomes from sealed inputs
were read. No settings, migration, push or deployment.

## Extension 2026-11-28: parity underlying and last-print buy stress (EN574)

Opt-in additions for [EN574](../2026-11-28-expiry-en574/PLAN.md):
`cp_underlying.py`, `bar_snapshot.mixed_snapshot`,
`BarRules.no_better_than_last`, a recorded decision close audited by
`audit_bars`, `BarView.parity` and `BarView.minute_index`, session dispatch in
`workflow.py`, and `test_cp_underlying.py`. See the engine guide.

Verified in Dev on base 0f00576a (tester checks; **no validator verdict**):

* `unittest test_engine test_bars` 30 OK before and after;
  `test_cp_underlying` 11 OK. They cover leg age and zero volume, strike
  eligibility and tie, later-bar independence of U, 09:16 and minute-bar
  visibility, the prospective flag, copy-only repeatable snapshots, refusal of
  a native 1 s index, the stress in both dispatcher and audit, an unchanged
  native default and the workflow path.
* Quote parity 24 books / 256 orders and raw parity 401 chunks / 158,831
  packets pass before and after.
* Trade-bar identity: every locally retained EN564 F/G/H native book (3,816
  books, 27,659 orders) rebuilt by `observations`/`book` equals the saved JSON
  before and after, same digest `0560cd26eb7cc6b811e2c6ca005abd29...`.
* Freezes made before this change bind the old engine file hashes. Verify
  those studies from their own commits.

### Fix before any family freeze: U is the double (K + C) - P

The first extension commit (2d8af1ca) emitted U as exact paise / 100. The EN574
Day-0 witness then matched every break but only 35 of 42 dates: 7 first
returns came earlier. Each is an exact tie (U equal to the edge in paise). The
frozen witness was computed as the double (K + C) - P, whose rounding of about
1e-11 rupee made those ties read as not yet returned. K + (C - P), paise / 100
and exact paise each miss the same 7 dates; (K + C) - P matches all 42.

U's close is now that left-to-right double; `round(close * 100)` still gives
exact paise, and a policy declares which it compares. This changes only the
parity tape. After the fix: 30 old and 12 parity tests pass, both parity gates
pass, and the 3,816-book digest is unchanged.

Dev research on branch codex/production-correction-hedge-p0. The parent of
this work was 585b022f. See git log for this package's delivery commit.
The [plan](PLAN.md) covers scope and rollback. To run a family, follow
[the engine guide](README.md) and the family playbook. No study is in progress.

## Verification

Runtime on this machine was C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe
3.11.9 with NumPy 1.26.4. Run the commands from Dev with `-B -W error::RuntimeWarning`;
the archived validators also used OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1.

- `-m unittest docs.research.simulation.expiry_replay.test_engine docs.research.simulation.expiry_replay.test_bars`
  exercises the quote and trade-bar dispatchers and shared audit. 27 tests.
  Scenarios include strict receipt ties, completed bars, 1/10/60-second clocks
  on the same inputs, funded orders, cancellations, unresolved positions,
  sliced sales and unchanged liquidity, matched buys, input hashes,
  immutable output and the Git freeze guard.
- `-m docs.research.simulation.expiry_replay.parity` matches 24 archived
  EN527-C0 and EN541 confirmed-boundary books across quantity, scenario and
  tariff. All 256 orders, decision clocks, fees, cash, risk and marked
  drawdowns matched. The two EN541 series use the original same-receipt batch
  convention explicitly. The default for new quote experiments is strict
  cross-token receipt ties. The archived entry generator remains in the
  reference bridge, which checks the shared executor rather than a new signal.
- `-m docs.research.simulation.expiry_replay.raw_parity` independently hashes
  all 401 archived raw November 17 chunks and matches 158,831 packets across
  an index, future and one call/put against the retained NPZ, including
  receipt/exchange clocks and populated depth.
- EN516 `tests46.py` passed 95 tests and reconstructed 19,515 transitions
  across 1,200 seeded sequences. EN554 `-m unittest test554` passed 28 tests
  and `deliver554.py verify` accepted 9 result commits, 288 records and
  4,480 audited order rows. Neither ancestor was edited.
- Atlas regenerated from Dev. The engine stays outside runtime import paths.

## Existing evidence

The metadata-only query on the read-only local Breeze history DB found at
least one same-day expiry, one-second option series on 151 NIFTY and 127
SENSEX dates from 2024 onward. This is a presence count. It does not certify
every contract, both rights, futures, warmup or a complete exit window.
The separate `expiry_ten_second_v2` table contains 56 NIFTY and 51 SENSEX
expiry dates in that period. The adapter can derive 10s/60s features from
the same sealed 1s stream, with gaps explicitly retained. The
[retained inventory](../2026-11-28-expiry-budget-amendment/inventory47.json)
lists six request-complete November cases and further partial cases.

A real-data no-money check loaded the archived one-second snapshots for
NIFTY 2026-11-17 and SENSEX 2026-11-05 and found 42 option series each.
Through 15:00, strict complete index/future bins were 20,699/11,953 at 1s,
2,069/66 at 10s and 344/0 at 60s on NIFTY, and 19,875/1,391, 1,429/0 and
79/0 on SENSEX. These are cumulative bins from the stored session, not an
entry-window score. Missing trade seconds in futures can make strict wider
bins unavailable. A policy must explicitly register how it handles that
coverage or use a separately supported input.

Production's TR01 capture-only recorder was inspected read-only at checkout
55b5e942. The container retained 401 chunks and 82 registered same-expiry
options for NIFTY November 17, 70 chunks and 82 for SENSEX November 19, and
401 chunks and 82 for SENSEX November 26. Those counts do not establish a
full lifecycle for every token. It records the subscribed chain with five
bid and ask levels. No new Production export was performed. The engine can
read an already sealed raw export directly.

No alternate strategies scored, no new download or reserved outcomes
opened, no settings or schema migration, no push or deployment. Separate
one-lot bar and received-depth proxy models are retained. Paid additions,
concurrent campaigns and carried cash across dates remain outside the
supported engine scope. Existing archival commands continue to reproduce
their source-specific contracts.

## Independent validation (2026-11-28, Claude Opus 5.5, controlling session)

Verdict: **PASS** for engine commit ecf9a087 within its stated scope.

- Re-ran the gates: 27 unit tests OK; parity 24 books / 256 orders match;
  raw_parity 401 chunks / 158,831 packets match.
- Independent recompute (not using audit.py) over the 24 parity books: every
  fill received after its decision and at or after decision + delay; every
  filled level within the displayed depth of that packet; whole lots only;
  premium, fees, ending cash, total fees and realized net reproduce exactly;
  risk peak within the 10,000 allowance on a 30,000 opening. 0 defects.
- Code review of engine.py, capital.py, bar_replay.py, the tape lookups and
  BarView: decisions see only packets received before the decision clock
  (strict ties by default) and bars completed by `clock - availability_lag`;
  bar fills use a later bar's open with outward tick rounding plus slippage and
  only bars with traded volume; the ledger asserts its cash and risk invariants
  on every event.
- Not a defect, owner note: entry and exit fills do not require the filling
  packet's exchange timestamp to be fresh (decision quotes do, at 2 seconds).
  This matches the archived convention that parity reproduces. A family that
  depends on fast markets should declare whether it wants a fill-freshness rule.
- Parity shows equivalence with the earlier accepted engine lineage, not a
  second independent model of the market; the TRADE_BAR_PROXY lane has no
  depth and supports one-lot timing claims only.
# EN604–613 external source clock extension (Dev only)

Opt-in `entry_period`/`entry_phase` separates causal source decisions from
unchanged native option management.52 shared tests pass. Default parity:
24 archived books,256 orders;401 raw chunks/158,831 packets. No live changes.
See the study at `../2026-11-29-expiry-en604` and its A1 afternoon scope.
# Prompt-fill switch (2026-11-29, Dev only)

Opt-in `BarRules.fill_at_decision_open` (needs `delay=0`) lets the bar starting at
the decision fill a buy or sale; `audit_bars` checks the same rule on its own.
Default unchanged: 58 shared tests pass; parity 24 books/256 orders; raw parity
401 chunks/158,831 packets; and with the switch off 2,432 EN584 books (1,376
orders) and 3,824 EN604 money books (7,264 orders) reproduce exactly. Freezes
that hash the old `bar_replay.py`/`audit.py` bytes (EN564, 574, 582, 584, 594,
604 among them) now fail their file check; run those checks on the files at
`668f7a3f`. No old freeze or receipt was edited.

Validator **PASS** (2026-11-29, Claude Opus 5.5, session
`ecf4d11f-8fb7-42d2-9767-ab7ce89751ad`), within the prompt-fill study's scope:
default off reproduces saved books, on requires zero delay, and each fill rule's
audit rejects the other rule's book.
