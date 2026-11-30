"""EN625 tests: the loader's doors and the registered rules.

Door tests point the loader at an empty fake database, so no test can read a
market row even if a door were broken. No older date is ever queried.
"""
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

import loader625 as L
import study625 as T

OLDER = L.older_dates()


class Doors(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.fake = self.tmp / "empty.sqlite"
        with sqlite3.connect(self.fake) as conn:
            conn.execute("CREATE TABLE candles(kind, underlying, expiry, strike, opt, interval, datetime,"
                         " open, high, low, close, volume)")

    def marker(self, sha):
        path = self.tmp / f"marker-{sha}.json"
        path.write_text(json.dumps(dict(freeze_sha256=sha)), encoding="utf-8")
        return path

    def test_the_authorised_list_is_the_hashed_42(self):
        self.assertEqual((len(OLDER), OLDER[0], OLDER[-1]), (42, "2024-10-04", "2025-07-22"))

    def test_opening_needs_a_marker_for_this_freeze(self):
        for marker, sha in ((self.tmp / "absent.json", "abc"), (self.marker("other"), "abc"),
                            (self.marker("abc"), None)):
            with self.assertRaises(PermissionError):
                L.Loader("OPENING", freeze_sha256=sha, source=self.fake, snapshots=self.tmp, marker=marker)

    def test_opening_refuses_any_unlisted_date_before_a_query(self):
        loader = L.Loader("OPENING", freeze_sha256="abc", source=self.fake, snapshots=self.tmp,
                          marker=self.marker("abc"))
        for day in ("2024-09-27", "2024-11-22", "2025-07-29", "2026-11-19", "2024-11-21"):
            with self.assertRaises(PermissionError):
                loader.rows(day)

    def test_rehearsal_refuses_older_unexposed_and_reserved_dates(self):
        loader = L.Loader("REHEARSAL", source=self.fake, snapshots=self.tmp)
        for day in (OLDER[0], OLDER[-1], "2024-11-22", "2026-11-19"):
            with self.assertRaises(PermissionError):
                loader.rows(day)

    def test_pricing_spec_refuses_nifty_and_unlisted_dates(self):
        base = dict(lot_units=20, tick_paise=5, lot_basis="x", native_seconds=60, availability_lag=0,
                    future_expiry=None, calendar=L.CALENDAR, tariff=None, database=None, exposure="OPENING")
        for underlying, day in (("NIFTY", OLDER[0]), ("SENSEX", "2024-09-27")):
            spec = L.LoaderSession(date=day, underlying=underlying, permitted=frozenset(OLDER), **base)
            with self.assertRaises(PermissionError):
                spec.verify_files()

    def test_older_dates_use_the_earlier_sale_rate(self):
        self.assertEqual({L.sell_rate(d) for d in OLDER}, {L.SELL_RATE})
        self.assertEqual(L.sell_rate("2026-04-02"), L.SELL_RATE_FROM_APRIL_2026)


def facts(**change):
    base = dict(pairs=80, pair_dates=38, edge_per_pair=100.0, edge_p_bootstrap=.03, chosen_net=500,
                chosen_net_without_best_two=10)
    return dict(base, **change)


class Rules(unittest.TestCase):
    def test_primary(self):
        self.assertEqual(T.primary_rule(facts())["verdict"], "PASS")
        self.assertEqual(T.primary_rule(facts(edge_p_bootstrap=.05))["verdict"], "NOT_CONFIRMED")
        self.assertEqual(T.primary_rule(facts(chosen_net_without_best_two=-1))["verdict"], "NOT_CONFIRMED")
        self.assertEqual(T.primary_rule(facts(edge_per_pair=0.0))["verdict"], "REJECTED")
        self.assertEqual(T.primary_rule(facts(pair_dates=14))["verdict"], "SUPPORT_BLOCKED")
        self.assertEqual(T.primary_rule(facts(pairs=29))["verdict"], "SUPPORT_BLOCKED")

    def test_forward_arms_follow_the_registration(self):
        arms = T.arm_eligibility("PASS", "NOT_SHOWN", 1)
        self.assertEqual([arms[a] for a in ("S-A", "S-B", "S-C")], ["may CONTINUE"] * 3)
        arms = T.arm_eligibility("PASS", "REJECTED", -1)
        self.assertEqual([arms[a] for a in ("S-A", "S-B", "S-C")],
                         ["may CONTINUE", "CONTROL_ONLY", "CONTROL_ONLY"])
        self.assertEqual(set(T.arm_eligibility("NOT_CONFIRMED", "PASS", 10).values()), {"CONTROL_ONLY"})

    def test_hold_table_is_paired_on_filled_buys(self):
        def cue(day, base, sale):
            horizons = {f"{s}|20": {label: sale for label, _ in T.E.HORIZONS} for s in T.M.SIDES}
            return dict(day=day, isolated={"20": {s: base for s in T.M.SIDES}}, horizons=horizons)
        rows = [cue("2025-01-01", dict(filled=True, net=100), dict(net=150)),
                cue("2025-01-01", dict(filled=False, net=None), None),
                cue("2025-01-07", dict(filled=True, net=-50), dict(net=-80))]
        got = T.hold_table(rows, 20)["15m"]["CHOSEN"]
        self.assertEqual((got["cues"], got["dates"], got["total"], got["sale_net"]), (2, 2, 20, 70))


if __name__ == "__main__":
    unittest.main()
