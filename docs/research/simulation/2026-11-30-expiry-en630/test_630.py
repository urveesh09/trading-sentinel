"""EN630 tests: contract mapping, D, the paired comparison and test (i).

The wiring test reads exposed signal-minute bars only: it asks each policy which
contract it would send at the decision, and prices nothing.
"""
import unittest

import numpy as np

import itm630 as K
import money618 as M
import promptfill as PF
import score615 as E
import study604 as S


class Contracts(unittest.TestCase):
    def test_in_the_money_and_mirrored_strikes(self):
        up = dict(clock=1, side=1, strike=80000.0, right="CE")
        down = dict(clock=2, side=-1, strike=80000.0, right="PE")
        self.assertEqual([(e["strike"], e["right"]) for e in K.itm_events([up, down])],
                         [(79900.0, "CE"), (80100.0, "PE")])
        self.assertEqual([(e["strike"], e["right"], e["side"]) for e in K.mirror_events([up, down])],
                         [(80100.0, "PE", -1), (79900.0, "CE", 1)])

    def test_every_exposed_signal_sends_exactly_the_wanted_contract(self):
        events, sent = PF.cross_cues(), 0
        for day, rows in sorted(events.items()):
            if not rows:
                continue
            tape = S.make_tape("SENSEX", day)
            for side in M.SIDES:
                enter = K.itm_policy(tape, rows, side)
                for event in rows:
                    wanted = K.wanted_contracts(event)[side]
                    if M.contract_status(tape, wanted) != "USABLE":
                        continue
                    intent = E.intent_at(tape, enter, event["clock"])
                    meta = tape.options[intent.token]
                    self.assertEqual((float(meta["strike"]), meta["type"]),
                                     (wanted["strike"], wanted["right"]))
                    self.assertTrue(intent.label.startswith("CROSS"))
                    sent += 1
        self.assertGreater(sent, 200)


class Allowance(unittest.TestCase):
    def test_ceiling_with_float_noise_floor_cap_and_support(self):
        self.assertEqual(K.allowance([3.0000000000001137] * 10), 3)
        self.assertEqual(K.allowance([2.4] * 5), 3)
        self.assertEqual(K.allowance([-1.0] * 5), 0)
        self.assertEqual(K.allowance([35.0] * 5), 20)
        self.assertEqual(K.allowance([3.0] * 4), 10)

    def test_itm_is_one_strike_inside_the_strike_nearest_spot(self):
        minutes = max(K.Q.MINUTES) + 1

        def record(bid, ask):
            return dict(bid=np.full(minutes, bid), ask=np.full(minutes, ask), bq=np.full(minutes, 20.0),
                        aq=np.full(minutes, 20.0), ltp=np.full(minutes, bid),
                        usable=np.ones(minutes, bool))

        day = "2026-09-10"
        options = {}
        for strike in (79900, 80000, 80100):
            for right in ("CE", "PE"):
                width = {79900: .30, 80000: .10, 80100: .50}[strike]
                options["SENSEX", day, strike, right] = record(100.0, 100.0 + width)
        book = dict(lot=dict(SENSEX=20), fut={("SENSEX", day): dict(ltp=np.full(minutes, 80010.0))},
                    opt=options)
        found = K.minute_differences(book, day)
        first = [f for f in found if f[0] == min(K.Q.MINUTES)]
        # spot = 80000 + mid(CE) - mid(PE) = 80000: CE in the money is 79900, PE is 80100
        self.assertEqual([(r, round(d, 6)) for _, r, d in first], [("CE", 4.0), ("PE", 8.0)])


def row(day, net_cue, net_itm, premium_cue=1000, premium_itm=2000):
    def side(net, premium):
        return dict(filled=net is not None, net=net, premium=premium, reserved=premium + 10)
    cue = dict(day=day, isolated={"20": dict(CHOSEN=side(net_cue, premium_cue),
                                             OPPOSITE=side(-50, premium_cue))})
    itm = dict(day=day, isolated={"23": dict(CHOSEN=side(net_itm, premium_itm),
                                             OPPOSITE=side(-80, premium_itm))})
    return cue, itm


class Paired(unittest.TestCase):
    def test_d_per_premium_and_unfilled(self):
        rows = [row("2026-01-01", 100, 260), row("2026-01-01", -100, -100), row("2026-01-08", 50, None),
                row("2026-01-15", 10, 40)]
        cues, itms = [a for a, _ in rows], [b for _, b in rows]
        out = K.paired(cues, itms, 20, 23)
        self.assertEqual((out["signals"], out["dates"], out["total"]), (3, 2, 190))
        expected = np.mean([np.mean([260 / 2000 - .1, -100 / 2000 + .1]), 40 / 2000 - .01])
        self.assertAlmostEqual(out["per_premium_date_mean"], expected)
        self.assertEqual(out["cue_mean_premium"], 1000)
        self.assertEqual(out["itm_mean_reserved"], 2010)
        zero = K.paired(cues, itms, 20, 23, unfilled_zero=True)
        self.assertEqual((zero["signals"], zero["total"]), (4, 140))

    def test_test_i_verdicts(self):
        good = dict(signals=40, dates=20, total=1000, p_t_one_sided=.01, p_bootstrap=.01,
                    total_without_best_two=500, per_premium_date_mean=.01)
        self.assertEqual(K.test_i(good, 100, .025)["verdict"], "PASS")
        self.assertEqual(K.test_i(good, -1, .025)["verdict"], "NOT_SHOWN")
        self.assertEqual(K.test_i(dict(good, per_premium_date_mean=-.01), 100, .025)["verdict"], "NOT_SHOWN")
        self.assertEqual(K.test_i(dict(good, p_bootstrap=.03), 100, .025)["verdict"], "NOT_SHOWN")
        self.assertEqual(K.test_i(dict(good, total=0), 100, .025)["verdict"], "REJECTED")
        self.assertEqual(K.test_i(dict(good, dates=14), 100, .025)["verdict"], "SUPPORT_BLOCKED")
        self.assertEqual(K.test_i(good, 100, .0125)["verdict"], "PASS")
        self.assertEqual(K.test_i(dict(good, p_t_one_sided=.02), 100, .0125)["verdict"], "NOT_SHOWN")

    def test_power_rises_with_effect(self):
        weak = K.power_half(dict(mean_per_date=10.0, sd=1000.0))
        strong = K.power_half(dict(mean_per_date=800.0, sd=1000.0))
        self.assertLess(weak["0.025"], .05)
        self.assertGreater(strong["0.025"], weak["0.025"])
        self.assertGreater(weak["0.025"], weak["0.0125"])


if __name__ == "__main__":
    unittest.main()
