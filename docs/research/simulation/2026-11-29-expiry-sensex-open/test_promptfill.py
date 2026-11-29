"""Study rules on made-up numbers. Each check has a case that must fail or change."""
from unittest import TestCase, main

import promptfill as P
import recompute_pf as R
import second_check as Q
from docs.research.simulation.expiry_replay.engine import Intent
from docs.research.simulation.expiry_replay.evidence import Tariff

TARIFF = Tariff(2360, .0004, .0015, 20, "test")


def trade(paid, got):
    buy = dict(key="1", premium=paid, fees=TARIFF.all(paid, True), units=20)
    sale = None if got is None else dict(key="1", premium=got, fees=TARIFF.all(got, False), units=20)
    net = (sale["premium"] - sale["fees"] if sale else 0) - paid - buy["fees"]
    return dict(buy=buy, sell=sale, net=net, gross=(got or 0) - paid, fees=buy["fees"] + (sale["fees"] if sale else 0))


def panel(nets_2025, nets_2026):
    daily = {}
    for year, nets in (("2025", nets_2025), ("2026", nets_2026)):
        for i, net in enumerate(nets):
            daily[f"{year}-01-{i + 1:02d}"] = [dict(net=net, gross=net, fees=0, sell={})]
    return P.totals(daily, ["2025", "2026"])


class Rules(TestCase):
    def test_ceiling_widens_by_the_extra_ticks_only(self):
        view = type("V", (), {"tick": 5})()
        enter = lambda v: Intent(1, 1000, "x")
        self.assertEqual(P.widened(enter, 0)(view).limit, 1000)
        self.assertEqual(P.widened(enter, 19)(view).limit, 1095)
        self.assertIsNone(P.widened(lambda v: None, 19)(view))

    def test_verdict_needs_total_each_year_and_without_two_best(self):
        good = panel([100] * 6, [100] * 6)
        self.assertEqual(P.verdict(good)["verdict"], "PASS")
        one_bad_year = P.verdict(panel([-10] * 6, [100] * 6))
        self.assertEqual((one_bad_year["verdict"], one_bad_year["checks"]["every_year_positive"]), ("FAIL", False))
        two_days = P.verdict(panel([900, 900] + [-10] * 4, [5] * 6))
        self.assertEqual(two_days["checks"], dict(net_positive=True, every_year_positive=True,
                                                  without_best_two_positive=False))
        self.assertEqual(P.verdict(panel([100] * 5, [100] * 4))["verdict"], "UNDERPOWERED")

    def test_unsold_lot_is_a_total_loss_and_rows_reconcile(self):
        buy = dict(key="1", side="BUY", premium=1000, fees=100)
        book = dict(orders=[buy], realized_net=0)
        self.assertEqual(P.trades_of(book)[0]["net"], -1100)
        with self.assertRaises(AssertionError):
            P.trades_of(dict(orders=[buy], realized_net=5))

    def test_repricing_charges_both_sides_and_is_identity_at_zero(self):
        row = trade(200_000, 260_000)
        self.assertEqual(P.repriced(row, 0, TARIFF), row["net"])
        extra = 5 * 19
        paid, got = 200_000 + extra * 20, 260_000 - extra * 20
        self.assertEqual(P.repriced(row, extra, TARIFF),
                         got - TARIFF.all(got, False) - paid - TARIFF.all(paid, True))
        self.assertLess(P.repriced(row, extra, TARIFF), row["net"])

    def test_rebuild_takes_the_decision_minute_only_when_told(self):
        clock = 780 * 60
        bars = {clock - 60: (100, 100, 1), clock: (101, 101, 1), clock + 60: (105, 105, 1)}
        series = {(100.0, "CE"): bars | {t: (105, 105, 1) for t in range(clock + 120, clock + 900, 60)}}
        cue = [dict(clock=clock, side=1, strike=100.0)]
        args = (series, cue, "CROSS", 400, 20, 5, .0004, .0015, 1, True)
        prompt = R.day_book(*args)["orders"]
        late = R.day_book(*args, include_decision=False)["orders"]
        self.assertEqual(prompt[0][2] - prompt[0][3], 0)
        self.assertEqual(late[0][2] - late[0][3], 60)
        self.assertNotEqual(prompt[0][4], late[0][4])
        self.assertEqual(prompt[1][2], prompt[1][3])

    def test_second_measure_signs_and_stamp(self):
        after = [(100, 10.0, 10.2), (102, 10.5, 11.0)]
        value = Q.measure(100, 10.0, .05, [(40, 9.0, 9.0)], after)
        self.assertEqual((value["after_1s_ticks"], value["worst_6s_ticks"]), (10.0, 20.0))
        self.assertTrue(value["open_matches_start_stamp"])
        self.assertFalse(value["open_matches_end_stamp"])
        self.assertIsNone(Q.measure(100, 10.0, .05, [], [(106, 10.0, 10.0)]))


if __name__ == "__main__":
    main()
