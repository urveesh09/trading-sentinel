# Shared expiry replay handover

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
