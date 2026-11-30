"""Synthetic tests of the EN627 signal and gate. No market data."""
from types import SimpleNamespace
import unittest

import numpy as np

import study627 as Study
import ulead627 as U

STRIKES = (79900.0, 80000.0, 80100.0)


def tape(index, premiums, volume=None, n=14):
    """premiums[(strike, 'CE'|'PE')] = list of closes by slot; slot 0 ends at minute 778."""
    strikes, kinds, symbols = [], [], []
    for k in STRIKES:
        for right in ("CE", "PE"):
            strikes.append(k)
            kinds.append(1 if right == "CE" else -1)
            symbols.append(f"SENSEX-x-{k:g}-{right}")
    q = np.full((n, len(strikes), 5), np.nan)
    for j, (k, kind) in enumerate(zip(strikes, kinds)):
        right = "CE" if kind == 1 else "PE"
        for i in range(n):
            close = premiums.get((k, right), [100.0] * n)[i]
            q[i, j] = (close, close, close, close, 10 if volume is None else volume.get((k, right, i), 10))
    return SimpleNamespace(n=n, minute=np.arange(778, 778 + n), close=np.asarray(index, float), q=q,
                           strikes=np.array(strikes), kinds=np.array(kinds), symbols=symbols)


def flat(n=14, value=100.0):
    return [value] * n


def up_cross():
    """Index 79950 throughout; U = 80000 + CE - PE at 80000 rises through 80000 at slot 5."""
    ce = flat()
    pe = flat()
    for i in range(14):
        ce[i] = 90.0 if i < 5 else 130.0   # U = 79990 before, 80030 from slot 5
    index = [79960.0] * 14
    return tape(index, {(80000.0, "CE"): ce, (80000.0, "PE"): pe})


class Signal(unittest.TestCase):
    def test_u_is_parity_at_the_nearest_strike_with_ties_low(self):
        t = tape([79950.0] * 14, {(79900.0, "CE"): flat(value=120.0), (79900.0, "PE"): flat(value=70.0)})
        listed, k0, u = U.u_series(t)
        self.assertEqual(k0[3], 79900.0)             # 79950 is a tie: the lower strike
        self.assertEqual(u[3], 79900.0 + 120.0 - 70.0)

    def test_u_needs_both_legs_traded(self):
        t = tape([79950.0] * 14, {}, volume={(79900.0, "PE", 4): 0})
        _, _, u = U.u_series(t)
        self.assertTrue(np.isnan(u[4]))
        self.assertTrue(np.isfinite(u[3]))

    def test_one_up_lead_when_u_crosses_before_the_index(self):
        found = U.cues(up_cross())
        self.assertEqual([(e["source_index"], e["side"], e["strike"], e["right"]) for e in found],
                         [(5, 1, 80000.0, "CE")])
        self.assertEqual(found[0]["clock"], (778 + 5) * 60)

    def test_no_lead_when_the_index_already_crossed(self):
        t = up_cross()
        t.close[5] = 80005.0                         # d(K - index_i) <= 0
        self.assertEqual([e for e in U.cues(t) if e["source_index"] == 5], [])

    def test_no_lead_when_the_index_was_across_at_the_previous_bar(self):
        t = up_cross()
        t.close[4] = 80010.0                         # C10: d(K - index_(i-1)) > 0 fails
        self.assertEqual([e for e in U.cues(t) if e["source_index"] == 5], [])

    def test_each_strike_and_side_once_a_day(self):
        ce = [90.0, 90.0, 90.0, 90.0, 90.0, 130.0, 90.0, 130.0, 90.0, 130.0, 90.0, 130.0, 90.0, 130.0]
        t = tape([79960.0] * 14, {(80000.0, "CE"): ce})
        ups = [e for e in U.cues(t) if e["side"] == 1 and e["strike"] == 80000.0]
        self.assertEqual(len(ups), 1)

    def test_down_lead_buys_a_put(self):
        ce = [130.0] * 5 + [90.0] * 9                # U 80030 -> 79990
        t = tape([80040.0] * 14, {(80000.0, "CE"): ce})
        found = U.cues(t)
        self.assertEqual([(e["side"], e["strike"], e["right"]) for e in found], [(-1, 80000.0, "PE")])

    def test_no_decision_before_1301(self):
        t = up_cross()
        t.minute = t.minute - 6                      # the crossing bar now ends 12:57
        self.assertEqual(U.cues(t), [])

    def test_planted_peek_moves_the_cue_earlier(self):
        self.assertEqual(U.cues(up_cross(), peek=1)[0]["source_index"], 4)

    def test_offset_uses_only_previous_ten_bars(self):
        t = up_cross()
        _, _, u = U.u_series(t)
        out = U.offsets(t, u)
        self.assertTrue(np.isnan(out[9]))
        self.assertAlmostEqual(out[10], float(np.median(u[0:10] - t.close[0:10])))

    def test_added_only_matches_strike_and_side(self):
        found = [dict(strike=80000.0, side=1), dict(strike=80000.0, side=-1)]
        self.assertEqual(U.added_only(found, [dict(strike=80000.0, side=1)]), found[1:])


def summary(pairs=50, dates=25, net=100, t=2.0, years=(1.0, 1.0)):
    edge = dict(pairs=pairs, dates=dates, t=t, edge_per_pair=1.0,
                by_year={"2025": dict(edge_per_pair=years[0]), "2026": dict(edge_per_pair=years[1])})
    return dict(levels={"20": dict(edge=edge, sides=dict(CHOSEN=dict(net=net)))})


def added(pairs, edge):
    return dict(levels={"20": dict(edge=dict(pairs=pairs, edge_per_pair=edge))})


NULL = {"1": dict(verdict="ABOVE_NULL")}


class Gate(unittest.TestCase):
    def test_all_six_must_hold(self):
        self.assertEqual(Study.gate(summary(), added(0, None), NULL)["verdict"], "PASS")
        for case in (dict(pairs=39), dict(dates=19), dict(net=0), dict(t=1.49), dict(years=(1.0, -1.0))):
            self.assertEqual(Study.gate(summary(**case), added(0, None), NULL)["verdict"], "FAIL", case)
        self.assertEqual(Study.gate(summary(), added(0, None), {"1": dict(verdict="NOT_ABOVE_NULL")})["verdict"],
                         "FAIL")

    def test_added_only_is_a_veto_only_with_twenty_pairs(self):
        self.assertEqual(Study.gate(summary(), added(19, -5.0), NULL)["verdict"], "PASS")
        self.assertEqual(Study.gate(summary(), added(20, -5.0), NULL)["verdict"], "FAIL")


if __name__ == "__main__":
    unittest.main()
