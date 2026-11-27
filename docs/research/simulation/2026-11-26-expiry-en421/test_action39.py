"""Exercise the same dispatcher used by the experiment, including canceled and unresolved orders."""
from copy import copy, deepcopy
from dataclasses import replace
import json
import unittest

import numpy as np

import action39 as A
from run39 import verify_day


class ActionProof(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = list(A.first_cases())
        for t in A.run37.books()["NIFTY"]:
            s = A.settings(cls.cases[0])
            with A.P.scope(t, s, A.B):
                pm = A.raw(t, "B", s)
                for i, plan in pm.items():
                    c = A.Case("FIXTURE", 422, "B", "ATM", "INDEX_BARRIER")
                    result, action = A.bind(t, A.Event(i, plan["d"], i), c, plan)
                    if result == "BOUND":
                        cls.t, cls.i, cls.original = t, i, plan
                        return
        raise AssertionError("No observed fixture")

    def fixture(self, case, kind):
        t = copy(self.t)
        t.q = np.array(t.q, copy=True)
        t.x = np.array(t.x, copy=True)
        t.close = t.x[:, 3]
        i, p = self.i, deepcopy(self.original)
        c = replace(case, policy="INDEX_BARRIER") if case.family == 421 else case
        result, z = A.bind(t, A.Event(i, p["d"], i), c, p)
        if result != "BOUND" and c.contract == "ORIGINAL_OTM":
            j = min([j for j in range(len(t.strikes)) if t.kinds[j] == p["d"] and
                     p["d"] * (t.strikes[j] - t.close[i]) > 0], key=lambda j: abs(t.strikes[j] - t.close[i]))
            p.update(j=j, limit=25.)
            t.q[i, j] = [20.] * 4 + [100_000.]
            result, z = A.bind(t, A.Event(i, p["d"], i), c, p)
        self.assertEqual(result, "BOUND")
        j = z["j"]
        t.q[i:, j] = [20.] * 4 + [100_000.]
        z["limit"] = 25.
        a = z["meta"]["action39"]
        a["order_limit"] = 25.
        t.x[i + 1:, 0] = t.x[i, 3]
        t.x[i + 1:, 3] = t.x[i, 3]
        t.x[i + 2, 3] -= p["d"] * (a["atr"] * 2)
        if kind == "nonfill":
            t.q[i + 1:i + 3, j, :4] = 40
        elif kind == "unresolved":
            t.q[i + 2:, j] = np.nan
        return t, ({i: z}, {"BOUND": 1}, [])

    def test_distinct_controls_and_fill_branches(self):
        variants = [c for c in self.cases if c.source == "B" and c.family == 422]
        for c in variants:
            for kind in ("funded", "nonfill", "unresolved"):
                with self.subTest(c=c.id, branch=kind):
                    t, pm = self.fixture(c, kind)
                    d, _ = A.replay(t, c, "ordinary", A.OPENING, 800000, override=pm)
                    verify_day(d, t, "ordinary")
                    self.assertEqual(d["campaigns"], kind != "nonfill")
                    self.assertEqual(d["unresolved"], kind == "unresolved")
                    if kind == "funded" and c.policy == "INDEX_BARRIER":
                        self.assertEqual([o.get("reason") for o in d["orders"] if o["side"] == "SELL"], ["INDEX_STOP39"])
                    encoded = json.dumps(A.R.clean(d), allow_nan=False)
                    self.assertEqual(json.loads(encoded)["cash"], d["cash"])

    def test_live_dispatcher_port_ledger_modes(self):
        variants = [c for c in self.cases if c.source == "B" and c.family == 421]
        for c in variants:
            t, (pm, count, fingerprint) = self.fixture(c, "funded")
            d, _ = A.replay(t, c, "ordinary", A.OPENING, 800000, override=(pm, count, fingerprint))
            self.assertEqual(d["campaigns"], 1)
            self.assertEqual(d["unresolved"], 0)
            self.assertEqual(d["journal"]["config"][2:4], (c.mode, c.slots))
            self.assertIn("sell_fill", [event[0] for event in d["journal"]["journal"]])
            self.assertLessEqual(d["risk_peak"], d["budget"])

    def test_archived_paid_add_serializes_without_initial_action_metadata(self):
        from run39 import reference
        case = self.cases[0]
        archive = reference("NIFTY")
        dates = {z["day"] for z in archive["days"]["ordinary"]
                 if any(e["side"] == "BUY" and e["pid"] != "C1:0" for e in z["bank"]["events"])}
        for t in A.run37.books()["NIFTY"]:
            if t.day in dates:
                day, _ = A.replay(t, case, "ordinary", A.OPENING, 800000)
                if any(e["side"] == "BUY" and e["pid"].split(":")[-1] != "0" for e in day["orders"]):
                    self.assertTrue(all(e["action"] is None for e in day["orders"]))
                    verify_day(day, t, "ordinary")
                    return
        self.fail("No archived paid addition exercised")

    def test_research_wallet_floors_and_allowance(self):
        self.assertEqual(A.allowance(A.OPENING, A.OPENING, A.MANDATES["PRIMARY"])[0], 800000)
        self.assertEqual(A.allowance(A.OPENING, A.OPENING, A.MANDATES["FLOOR20000"])[0], 1000000)
        self.assertEqual(A.allowance(2490000, 4300000, A.MANDATES["PRIMARY"])[0], 0)


def run_tests():
    import test_capital39

    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(m)
                               for m in (test_capital39, __import__("test_action39")))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise RuntimeError("Research mechanics failed")
    return dict(status="PASS", tests=result.testsRun, independent_random_paths=1200,
                reconstructed_synthetic_transitions=19515)


if __name__ == "__main__":
    run_tests()
