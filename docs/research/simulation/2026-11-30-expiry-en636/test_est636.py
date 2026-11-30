"""Checks of the EN637 estimator against hand arithmetic (no market data)."""
from math import sqrt
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import est636 as E  # noqa: E402


def synthetic_day(date, seed, drift=0.0, noise=3.0):
    """Gaussian random-walk minute bars 13:59-15:29 with high/low around the close; S = full time average + noise."""
    rng = Random(seed)
    price, bars = 24000.0, {}
    for m in range(E.PRE - 1, E.OPEN + 30):
        price += rng.gauss(drift, 2.0)
        bars[m] = (price + abs(rng.gauss(0, 1)), price - abs(rng.gauss(0, 1)), price)
    day = E.Day(date, bars, 0.0)
    day.official = day.a_full() + 0.5 + rng.gauss(0, noise)
    return day


class State(unittest.TestCase):
    def test_a_t_i_t_sigma_by_hand(self):
        d = synthetic_day("2025-01-02", 1)
        t = 20
        known = [d.p(E.OPEN + j) for j in range(t)]
        steps = [d.close(m) - d.close(m - 1) for m in range(E.PRE, E.OPEN + t)]
        st = d.state(t)
        self.assertAlmostEqual(st["A"], sum(known) / t, 9)
        self.assertEqual(st["I"], d.bars[E.OPEN + t - 1][2])
        mean = sum(steps) / len(steps)
        sd = sqrt(sum((x - mean) ** 2 for x in steps) / (len(steps) - 1))
        self.assertAlmostEqual(st["sigma"], sd, 9)
        self.assertEqual(len(steps), 60 + t)

    def test_no_lookahead_and_live_bars_agree(self):
        d = synthetic_day("2025-01-02", 2)
        for t in (1, 15, 28):
            before = d.state(t)
            # change every bar that starts at 15:t or later: the state at clock t must not move
            for m in range(E.OPEN + t, E.OPEN + 30):
                d.bars[m] = (1.0, 0.5, 0.75)
            self.assertEqual(d.state(t), before)
            rows = [(m, *v) for m, v in sorted(d.bars.items()) if m <= E.OPEN + t - 1]
            self.assertEqual(E.state_from_bars(rows, t), before)
            d = synthetic_day("2025-01-02", 2)
        rows = [(m, *v) for m, v in sorted(d.bars.items()) if m <= E.OPEN + 14 and m != E.OPEN + 5]
        self.assertIsNone(E.state_from_bars(rows, 15))                 # a gap: no estimate

    def test_missing_bar_refused(self):
        d = synthetic_day("2025-01-02", 3)
        del d.bars[E.OPEN + 7]
        with self.assertRaises(ValueError):
            E.Day("2025-01-02", d.bars, 1.0)


class Model(unittest.TestCase):
    def test_variance_of_the_average_of_a_random_walk(self):
        for n in (1, 2, 5, 15):
            exact = sum(m * m for m in range(1, n + 1)) / n ** 2         # sigma = 1
            self.assertAlmostEqual((n + 1) * (2 * n + 1) / (6 * n), exact, 12)

    def test_mean_and_sd_by_hand_and_the_floor(self):
        model = E.Model(beta=1.5, b=6.0, k=1.2, floors={t: 0.8 for t in range(1, 29)})
        st = dict(t=20, A=24000.0, I=24010.0, sigma=2.0)
        w, n = 20 / 30, 10
        var_r = 4.0 * (n + 1) * (2 * n + 1) / (6 * n)
        m, sd = model.mean_sd(st)
        self.assertAlmostEqual(m, w * 24001.5 + (1 - w) * 24010.0, 9)
        self.assertAlmostEqual(sd, 1.2 * sqrt((1 - w) ** 2 * var_r + (w * 6.0) ** 2), 9)
        low = model.mean_sd(dict(st, sigma=0.1))                          # below the floor: the floor is used
        floor = model.mean_sd(dict(st, sigma=0.8))
        self.assertEqual(low, floor)
        self.assertEqual(model.mean_sd(st, k=1.0)[1] * 1.2, sd)

    def test_sd_shrinks_through_the_window_for_the_moving_part(self):
        model = E.Model(0.0, 0.0, 1.0, {t: 1.0 for t in range(1, 29)})
        sds = [model.mean_sd(dict(t=t, A=0.0, I=0.0, sigma=1.0))[1] for t in range(1, 29)]
        self.assertTrue(all(a > b for a, b in zip(sds, sds[1:])))


class FairValue(unittest.TestCase):
    def test_put_call_parity_and_limits(self):
        for m, sd, strike in ((24000.0, 8.0, 24010), (24000.0, 3.0, 23950), (24000.0, 12.0, 24100)):
            call, p_call = E.fair_value("CE", strike, m, sd)
            put, p_put = E.fair_value("PE", strike, m, sd)
            self.assertAlmostEqual(call - put, m - strike, 9)
            self.assertAlmostEqual(p_call + p_put, 1.0, 12)
        call, _ = E.fair_value("CE", 24000, 24000.0, 5.0)
        self.assertAlmostEqual(call, 5.0 * E.phi(0), 12)                  # at the money: sd * phi(0)
        deep, p = E.fair_value("CE", 23900, 24000.0, 0.5)
        self.assertAlmostEqual(deep, 100.0, 6)
        self.assertAlmostEqual(p, 1.0, 6)
        far, p = E.fair_value("PE", 23900, 24000.0, 0.5)
        self.assertLess(far, 1e-12)
        self.assertLess(p, 1e-12)

    def test_normal_functions(self):
        self.assertAlmostEqual(E.Phi(0), 0.5, 12)
        self.assertAlmostEqual(E.Phi(1.645), 0.95, 3)
        self.assertAlmostEqual(E.Phi(-1.0) + E.Phi(1.0), 1.0, 12)


class FitAndGate(unittest.TestCase):
    def test_fit_numbers_by_hand_on_two_days(self):
        days = [synthetic_day("2024-06-06", 10), synthetic_day("2024-06-13", 11)]
        model, detail = E.fit(days)
        e = [d.official - d.a_full() for d in days]
        self.assertAlmostEqual(model.beta, sum(e) / 2, 9)
        self.assertAlmostEqual(model.b, sqrt(sum(x * x for x in e) / 2), 9)
        self.assertEqual(model.floors.keys(), set(range(1, 29)))
        for t in (1, 14, 28):
            a, b2 = sorted(d.state(t)["sigma"] for d in days)
            self.assertAlmostEqual(model.floors[t], a + 0.1 * (b2 - a), 9)     # 10th percentile of two values
        # k makes the pooled z standard deviation exactly 1
        z = []
        for d in days:
            for t in E.CLOCKS_FIT:
                m, sd = model.mean_sd(d.state(t))
                z.append((d.official - m) / sd)
        import numpy as np
        self.assertAlmostEqual(float(np.std(z, ddof=1)), 1.0, 9)
        self.assertEqual(detail["n_z"], 2 * len(E.CLOCKS_FIT))

    def test_gate_arithmetic(self):
        days = [synthetic_day(f"2025-{1 + i // 20:02d}-{1 + i % 20:02d}", 100 + i) for i in range(56)]
        fit_days = [synthetic_day(f"2024-{1 + i // 20:02d}-{1 + i % 20:02d}", 200 + i) for i in range(16)]
        model, _ = E.fit(fit_days)
        result = E.gate(model, days)
        self.assertEqual(set(result["clocks"]), {"15:15", "15:20", "15:25", "15:28"})
        for row in result["clocks"].values():
            z = E.z_scores(model, days, int(row["clock"][3:]))
            self.assertAlmostEqual(row["mean_z"], float(z.mean()), 12)
            self.assertEqual(row["mean_ok"], abs(row["mean_z"]) <= 0.25)
            self.assertEqual(row["cover_ok"], 0.82 <= row["cover90"] <= 0.96)
        self.assertEqual(result["pass_"], all(r["mean_ok"] and r["sd_ok"] and r["cover_ok"]
                                              for r in result["clocks"].values()))


if __name__ == "__main__":
    unittest.main()
