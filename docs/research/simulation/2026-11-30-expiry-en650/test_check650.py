"""The separate rebuild (check650.py) agrees with the study on the invented day and notices when the study is wrong."""
from copy import deepcopy
from pathlib import Path
import ast
import sqlite3
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "2026-11-30-expiry-en643"))
import check650 as K  # noqa: E402
import en650 as P  # noqa: E402
import synth650 as S  # noqa: E402


class Checker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        db = S.build_db(root / "h.sqlite")
        cls.export, digest = S.build_export(root / "export")
        cls.conn = sqlite3.connect(str(db))
        cls.results = P.score_days([S.DAY], cls.export, cls.conn, {S.DAY: digest})

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.tmp.cleanup()

    def run_check(self, results):
        return K.check(results, self.conn, self.export, [S.DAY], results["day_files"])

    def test_it_imports_nothing_from_the_study(self):
        tree = ast.parse((HERE / "check650.py").read_text(encoding="utf-8"))
        imported = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        imported |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertFalse(imported & {"en650", "en648", "common643", "expiry_e02", "expiry_paper", "synth650", "docs"})

    def test_agrees_on_the_invented_day(self):
        out = self.run_check(self.results)
        self.assertEqual(out["mismatches"], 0, out["problems"])
        self.assertGreater(out["compared"], 300)
        self.assertEqual(out["base_measures_fully_checked"], sum(r["picked"] for r in self.results["base"]))     # every picked draw (amendment 1)

    def test_a_wrong_ask_is_found(self):
        bad = deepcopy(self.results)
        bad["bursts"][0]["ask60"] += 0.05
        self.assertGreaterEqual(self.run_check(bad)["mismatches"], 1)

    def test_a_wrong_pick_is_found(self):
        bad = deepcopy(self.results)
        bad["bursts"][0]["strike"] = 24100.0
        self.assertGreaterEqual(self.run_check(bad)["mismatches"], 1)

    def test_a_wrong_burst_list_is_found(self):
        bad = deepcopy(self.results)
        bad["bursts"] = bad["bursts"][:-1]
        self.assertGreaterEqual(self.run_check(bad)["mismatches"], 1)

    def test_a_wrong_base_minute_is_found(self):
        bad = deepcopy(self.results)
        bad["base"][0]["t"] += 1
        self.assertGreaterEqual(self.run_check(bad)["mismatches"], 1)

    def test_a_wrong_verdict_is_found(self):
        bad = deepcopy(self.results)
        bad["verdict"]["E_naive"] += 5.0
        self.assertGreaterEqual(self.run_check(bad)["mismatches"], 1)
        bad = deepcopy(self.results)
        bad["verdict"]["outcome"] = "ASK_DIP"
        self.assertGreaterEqual(self.run_check(bad)["mismatches"], 1)

    def test_a_wrong_file_hash_is_found(self):
        bad = deepcopy(self.results)
        bad["day_files"][S.DAY]["sha256"] = "0" * 64
        self.assertGreaterEqual(self.run_check(bad)["mismatches"], 1)


if __name__ == "__main__":
    unittest.main()
