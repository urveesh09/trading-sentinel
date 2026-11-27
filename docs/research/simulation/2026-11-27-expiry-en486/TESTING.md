# Verification commands

The inherited and new mechanics tests ran together in the isolated Python
3.11.9 scientific environment with `-B -W error::RuntimeWarning` and single-threaded
BLAS. All 53 passed. The independent FIFO fixture reconstructed 19,515
transitions in 1,200 seeded paths.

```python
import sys
import unittest
import common44

common44.ancestors()
modules = """
test44 test43 test_economics43 test_cross43 test_gates43 test42 test_entry40
test_capital39 test_repair41 test_actions41 test_learn41 test_held41
test_wait41 test_policy41
""".split()
suite = unittest.defaultTestLoader.loadTestsFromNames(modules)
sys.exit(not unittest.TextTestRunner().run(suite).wasSuccessful())
```

`verify44.py archive` checked 6,176 minute order cash and unit records, 18
received order records against raw depth packets, 19,958 minute day records,
1,032 shared-wallet days and 1,450 combined wallet journal events. These
counts include explicitly repeated matched controls. It verified the 22 raw
ledger hashes and content-addressed ZIP. Same-clock matched one-lot routing
fills did not provide any alternate strike with exactly equal required reserve.

The archived arithmetic does not independently recreate all source
decisions or every model fit. Source parity was checked through the marked
controls, 12 raw-prefix recomputations, mechanics and declared configuration.
Fee sensitivities used a legacy broker charge rather than an attested tariff.
