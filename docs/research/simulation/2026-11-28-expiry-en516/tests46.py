"""Run the inherited suite, budget helper and new mechanics in one process."""
import sys
import unittest

from common46 import HERE
from common44 import ancestors

ancestors()
modules = """
test44 test43 test_economics43 test_cross43 test_gates43 test42 test_entry40
test_capital39 test_repair41 test_actions41 test_learn41 test_held41
test_wait41 test_policy41 test45 test_economics45 test_opportunity45 test_mechanism45
test_contracts47 test_budget46 test_reactive46 test_seconds46 test_second_exit46 test_distinct46
""".split()
suite=unittest.defaultTestLoader.loadTestsFromNames(modules)
raise SystemExit(not unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful())
