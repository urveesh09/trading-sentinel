"""Pre-score contract, chronology and legging fixtures for the shared label panel."""
from copy import copy
from dataclasses import replace
from importlib.metadata import version
import sys
import unittest

import numpy as np

import action39 as A
import forecast39 as F
import labels39 as L
import label_panel39 as Panel
import run39 as Run
from action39 import HERE, R
from test_action39 import ActionProof


class LabelChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ActionProof.setUpClass()

    def test_first_passage_agrees_with_funded_runtime(self):
        c = A.Case("CHECK_LABEL", 423, "B", "ATM", "NET_PREMIUM", params=(("target", .2),))
        for scenario in ("funded", "nonfill", "unresolved"):
            t, (pm, stats, fingerprints) = ActionProof().fixture(c, scenario)
            i = ActionProof.i
            p = pm[i]
            a = p["meta"]["action39"]
            a["horizon"] = 20
            for arm in ("ordinary", "adverse"):
                label = L.policy_exit(t, i, p["j"], a, arm, .2)
                row, _ = A.replay(t, c, arm, A.OPENING, 1000000, override=(pm, stats, fingerprints))
                self.assertEqual(label.net, row["net"])
                self.assertEqual(label.buy, next((o["i"] for o in row["orders"] if o["side"] == "BUY"), None))
                self.assertEqual(label.sell, next((o["i"] for o in row["orders"] if o["side"] == "SELL"), None))
                self.assertEqual(label.event == "UNRESOLVED", bool(row["unresolved"]))

    def test_pairs_fill_independently_and_unwind_only_after_last_attempt(self):
        t = copy(ActionProof.t)
        t.q = np.array(t.q, copy=True)
        i = ActionProof.i
        a, b = 0, 1
        t.q[i:i + 50, [a,b]] = [20.,20.,20.,20.,100_000.]
        t.q[i + 1:i + 3, b, :4] = 45
        legs = ((a, 25., 155000), (b, 25., 155000))
        result = L.pair_exit(t, i, legs, "ordinary")
        self.assertEqual(result["event"], "UNBALANCED")
        self.assertEqual([(side, j, k) for side, j, k, px in result["orders"]],
                         [("BUY", a, i+1), ("SELL", a, i+3)])
        self.assertLess(result["net"], 0)
        t.q[i + 1:i + 3, b, :4] = 20
        both = L.pair_exit(t, i, legs, "ordinary")
        self.assertFalse(both["legging"])
        self.assertEqual(len(both["orders"]), 4)
        t.q[i + 3:, a] = np.nan
        t.q[i + 1:i + 3, b, :4] = 45
        stuck = L.pair_exit(t, i, legs, "ordinary")
        self.assertEqual(stuck["unresolved"], 1)
        self.assertEqual(len(stuck["orders"]), 1)

    def test_features_independent_of_previously_unseen_prices(self):
        c = A.Case("CHECK_CLOCK", 423, "B", "ATM", "NET_INDEX")
        t, (pm, _, _) = ActionProof().fixture(c, "funded")
        i = ActionProof.i
        p = pm[i]
        before = L.features(t, i, p["j"], p["meta"]["action39"])
        t.x[i + 1:] *= 2
        t.q[i + 1:] *= 2
        self.assertEqual(before, L.features(t, i, p["j"], p["meta"]["action39"]))

    def test_exact_grid_and_trade_vs_cash_choice(self):
        cases = list(Panel.model_grid())
        self.assertEqual(len(cases), 22)
        self.assertEqual([policy for _, _, policy in Panel.target_keys()].count("NET_PREMIUM"), 3)
        rows = [("2026-01-01", {"minute": 780}), ("2026-01-01", {"minute": 780}),
                ("2026-01-01", {"minute": 783})]
        picks = F.choose(rows, [[90, 30], [36, 35], [10, -8]])
        self.assertEqual(len(picks), 1)
        self.assertEqual(picks[0][2], [36, 35])


def main():
    path = HERE / "forecast-freeze.json"
    if path.exists():
        raise FileExistsError(path)
    earlier = Run.guard()
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(LabelChecks))
    if not result.wasSuccessful():
        raise ValueError("Action label mechanics failed")
    files = ("labels39.py", "label_panel39.py", "forecast39.py", "prepare_forecast39.py", "FORECAST_CONTRACT.md")
    R.atomic(path, dict(files={n: R.sha(HERE / n) for n in files},
                        ancestor=A.run37.ancestor_sources(), evidence=earlier["evidence"],
                        source=R.sha(Run.FREEZE), cases=list(Panel.model_grid()), tests=result.testsRun,
                        packages={k: version(k) for k in ("numpy", "scikit-learn")}))
    print("Forecast source sealed before new label generation", flush=True)


if __name__ == "__main__":
    main()
