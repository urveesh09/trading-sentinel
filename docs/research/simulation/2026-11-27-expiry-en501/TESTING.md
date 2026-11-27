# Verification commands

Each score enforces the relevant committed freeze and verifies the working
source and input hashes. The active economics freeze is economics-v2.
Negative starting conditions in fixtures include unauthorized depth,
over-limit offers, missing bids, unsupported source clocks, an out-of-contract
cash observation and a nonmarketable initial packet.

From this folder, use the Python 3.11.9 Sentinel scientific virtual environment
with -B -W error::RuntimeWarning and single-threaded BLAS.

| Task | Command |
| --- | --- |
| Verify predecessor archive and delivery | python ../2026-11-27-expiry-en486/verify44.py verify |
| Synthetic qualification | python evidence45.py score |
| Recompute exact dated economics and stress | python economics45.py score NIFTY and score SENSEX |
| Opportunity attribution | python opportunity45.py score NIFTY, score SENSEX and score Q |
| One-expiry order mechanics | python mechanism45.py score |
| Build or verify immutable delivery | python verify45.py build before delivery commit and python verify45.py verify after |

The expanded suite of 65 tests passed. Module selection follows the exact
53-test predecessor suite plus test45, test_economics45, test_opportunity45
and test_mechanism45. The seeded independent FIFO oracle reconstructed 19,515
transitions across 1,200 paths. The predecessor verifier checked 22 raw-ledger
members and reconciled 6,176 minute order records, 18 received order records,
1,450 joint journal events, and 15 family commit identities.

The four newer test modules exercise the new study computation and lineage
boundaries. EN502's initial non-scoring freeze used the wrong module namespace
in the P21 thesis-only accessor. It was superseded before accepting market
results by a freeze with a complete thesis dispatch smoke. The correction
did not change P21's original score path, decisions, fees or seed. The old
freeze remains in Git, along with the new one.

Reported cash is model cash. Market replay uses pre-existing archive files,
never a broker login. No configuration, migration, production release,
normal F&O execution or recorder action occurs here.
