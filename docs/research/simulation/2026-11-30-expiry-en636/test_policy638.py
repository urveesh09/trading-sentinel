"""EN638/EN639 policy checks on a synthetic NIFTY expiry afternoon (no market data)."""
from contextlib import closing
from math import ceil
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build636 as B  # noqa: E402
import est636 as E  # noqa: E402
import policy638 as P  # noqa: E402
from docs.research.simulation.expiry_replay.audit import audit_bars  # noqa: E402
from docs.research.simulation.expiry_replay.bar_replay import BarRules, FilledBarPosition, simulate  # noqa: E402
from docs.research.simulation.expiry_replay.bars import BarSession, BarTape, BarView  # noqa: E402
from docs.research.simulation.expiry_replay.engine import Intent, Settings, reserve  # noqa: E402
from docs.research.simulation.expiry_replay.evidence import Calendar, File, Settlement  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import RESEARCH, digest  # noqa: E402

DAY, LOT = "2025-07-24", 75
MODEL = dict(beta=-2.0, b=4.0, k=0.8, floors={t: 0.5 for t in range(1, 29)})
PARAMS = dict(model=MODEL, threshold_rupees=150, mark_ticks=6, reach_steps=8, min_price=0.5, exit_margin_rupees=100)
CFG = Settings(0, hold=3600, ttl=60, stop_percent=100, target_percent=None)
RULES = BarRules(60, 6, cash_settle=True, one_position=True)


def index_close(m):
    return 24000.0 + (m - 900) * 0.2


def build(folder, price, *, official=24010.0, volume=lambda r, k, m: 100, index=index_close,
          strikes=range(23500, 24550, 50)):
    path = Path(folder) / "t.sqlite"
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""CREATE TABLE candles(kind TEXT, underlying TEXT, expiry TEXT, strike REAL, opt TEXT,
                      interval TEXT, datetime TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL)""")
        for m in range(E.PRE - 1, E.OPEN + 30):
            c = index(m)
            stamp = f"{DAY} {m // 60:02d}:{m % 60:02d}:00"
            db.execute("INSERT INTO candles VALUES ('index','NIFTY','',0,'','1minute',?,?,?,?,?,0)",
                       (stamp, c, c + .5, c - .5, c))
            if m < E.OPEN:
                continue
            for k in strikes:
                for r in ("CE", "PE"):
                    p = price(r, k, m)
                    if p is not None:
                        db.execute("INSERT INTO candles VALUES ('option','NIFTY',?,?,?,'1minute',?,?,?,?,?,?)",
                                   (DAY, k, r, stamp, p, p, p, p, volume(r, k, m)))
    spec = BarSession(DAY, "NIFTY", LOT, 5, "fixture", 60, 0, None, Calendar.late_expiry(), B.tariff(DAY, LOT),
                      File(path, digest(path)), settlement=Settlement(round(official * 100), "fixture"))
    return BarTape(spec)


def flat_price(r, k, m):
    """A plain chain: time value near the money, intrinsic elsewhere, never below 0.55."""
    c = index_close(m)
    intrinsic = max(c - k, 0) if r == "CE" else max(k - c, 0)
    return round(max(intrinsic + max(0, 6 - abs(k - c) / 15), 0.55) * 20) / 20


def state_at(tape, minute):
    return E.state_from_bars([(b.start // 60, b.high, b.low, b.close) for b in tape.raw[tape.spot]
                              if b.start // 60 < E.OPEN + minute], minute)


def expected_edge(tape, clock, token, st):
    """The edge rebuilt from the written rule, independently of policy638."""
    m, sd = E.Model(**MODEL).mean_sd(st)
    meta = tape.options[token]
    bar = [b for b in tape.raw[token] if b.end == clock][0]
    ref_paise = (ceil(bar.close * 100 / 5 - 1e-8) + 6) * 5
    fv, p = E.fair_value(meta["type"], meta["strike"], m, sd)
    tariff = tape.spec.tariff
    fees = tariff.fixed + round(ref_paise * LOT * tariff.buy_rate)
    cost = tariff.exercise_rate * fv * 100 * LOT + tariff.exercise_fixed * p
    return (fv * 100 - ref_paise) * LOT - fees - cost, fv, ref_paise


class Policy(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory(dir=RESEARCH)
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def view(self, tape, minute):
        return BarView(tape, 54000 + minute * 60, 60, True)

    def test_members_match_the_written_rule(self):
        tape = build(self.folder, flat_price)
        view = self.view(tape, 20)
        got = {c["token"]: c for c in P.members(view, E.Model(**MODEL), PARAMS)}
        st = state_at(tape, 20)
        self.assertTrue(got)
        for token, c in got.items():
            edge, fv, ref = expected_edge(tape, view.clock, token, st)
            self.assertAlmostEqual(c["edge"], edge, 6)
            self.assertAlmostEqual(c["fv"], fv, 9)
            self.assertEqual(c["ref"], ref)
            self.assertLessEqual(abs(c["strike"] - st["I"]), 400)
            self.assertGreaterEqual(c["close"], 0.5)

    def test_reach_price_floor_volume_and_freshness_exclusions(self):
        def price(r, k, m):
            if r == "CE" and k == 24000 and m == 919:     # the bar ending at 15:20 closes below Rs 0.50
                return .45
            return flat_price(r, k, m)

        def volume(r, k, m):
            return 0 if (r == "PE" and k == 24050 and m == 919) else 100

        def gap(r, k, m):                                 # no bar at all in the minute before 15:20
            return None if (r == "CE" and k == 24100 and m == 919) else price(r, k, m)

        tape = build(self.folder, gap, volume=volume)
        view = self.view(tape, 20)
        got = {(c["right"], c["strike"]) for c in P.members(view, E.Model(**MODEL), PARAMS)}
        self.assertNotIn(("CE", 24000.0), got)             # price below the floor
        self.assertNotIn(("PE", 24050.0), got)             # the decision bar did not trade
        self.assertNotIn(("CE", 24100.0), got)             # no bar ended at the decision clock
        self.assertTrue(got and all(abs(k - index_close(919)) <= 400 for _, k in got))
        self.assertIn(("CE", 24150.0), got)

    def test_decision_uses_only_bars_before_the_clock(self):
        tape = build(self.folder, flat_price)
        for minute in (15, 22, 28):
            clock = 54000 + minute * 60
            base = P.members(BarView(tape, clock, 60, True), E.Model(**MODEL), PARAMS)
            with TemporaryDirectory(dir=RESEARCH) as other:
                warped = build(other, lambda r, k, m: flat_price(r, k, m) if m < 900 + minute else 9.0,
                               index=lambda m: index_close(m) if m < 900 + minute else 25000.0,
                               official=24999.0)
                again = P.members(BarView(warped, clock, 60, True), E.Model(**MODEL), PARAMS)
            self.assertTrue(base)
            self.assertEqual(base, again)

    def test_threshold_tie_break_and_affordability(self):
        tape = build(self.folder, flat_price)
        cands = P.members(self.view(tape, 25), E.Model(**MODEL), PARAMS)
        top = max(cands, key=lambda c: c["edge"])
        self.assertIsNone(P.best(cands, top["edge"] + 1))
        self.assertEqual(P.best(cands, top["edge"] - 1)["token"], top["token"])
        tied = [dict(c, edge=1000.0, index=24000.0) for c in cands[:6]]
        pick = P.best(tied, 500.0)
        self.assertTrue(any(not c["affordable"] for c in tied) and any(c["affordable"] for c in tied))
        want = min((c for c in tied if c["affordable"]),
                   key=lambda c: (abs(c["strike"] - 24000.0), c["strike"], c["right"] != "CE"))
        self.assertEqual((pick["strike"], pick["right"]), (want["strike"], want["right"]))
        self.assertIsNone(P.best([dict(c, edge=1e9, affordable=False) for c in cands[:3]], 1.0))

    def test_ceiling_is_the_dearest_tick_inside_the_allowance(self):
        spec = build(self.folder, flat_price).spec
        top = P.ceiling(spec)
        self.assertLessEqual(reserve(1, top, spec.tariff) + spec.tariff.fixed, 1_000_000)
        self.assertGreater(reserve(1, top + 5, spec.tariff) + spec.tariff.fixed, 1_000_000)
        self.assertEqual(top % 5, 0)

    def test_end_to_end_buy_settle_and_audit(self):
        def price(r, k, m):                                # one call is very cheap from 15:15: the best edge
            return 4.0 if (r == "CE" and k == 23950 and m >= 915) else flat_price(r, k, m)

        tape = build(self.folder, price, official=24060.0)
        row = simulate(tape, CFG, RULES, P.make_bar_entry(PARAMS), period=60)
        audit_bars(tape, CFG, RULES, row)
        buy, settle = row["orders"]
        self.assertEqual((buy["side"], settle["side"]), ("BUY", "SETTLE"))
        self.assertEqual(buy["proxy_open"], buy["decision"] + 60)
        self.assertGreaterEqual(buy["decision"], 54000 + 15 * 60)
        self.assertEqual(row["open_lots"], 0)
        label = row["trace"][0]["label"]
        self.assertTrue(label.startswith("EN638 t=") and "edge=" in label)
        meta = tape.meta[buy["token"]]
        intrinsic = (24060.0 - meta["strike"]) if meta["type"] == "CE" else (meta["strike"] - 24060.0)
        self.assertEqual(settle["premium"], max(0, round(intrinsic * 100)) * LOT)

    def test_no_trade_when_nothing_clears_the_threshold(self):
        tape = build(self.folder, flat_price, official=24000.0)
        row = simulate(tape, CFG, RULES, P.make_bar_entry(dict(PARAMS, threshold_rupees=10 ** 6)), period=60)
        self.assertEqual((row["orders"], row["trace"]), ([], []))

    def test_fair_value_exit_rule(self):
        tape = build(self.folder, flat_price)
        view = self.view(tape, 22)
        token = next(t for t, mt in tape.options.items() if mt["type"] == "CE" and mt["strike"] == 24000)
        pos = FilledBarPosition(Intent(token, 10_000, "x"), 54000 + 21 * 60, LOT, 100_000, 3000)
        check = P.make_filled_exit(dict(PARAMS))(view, pos)
        m, sd = E.Model(**MODEL).mean_sd(state_at(tape, 22))
        fv, p = E.fair_value("CE", 24000.0, m, sd)
        tariff = tape.spec.tariff
        expected = fv * 100 * LOT - (tariff.exercise_rate * fv * 100 * LOT + tariff.exercise_fixed * p)
        self.assertEqual(check(view, expected + 10_000 + 1), "FV_EXIT")
        self.assertIsNone(check(view, expected + 10_000 - 1))
        self.assertIsNone(check(view, None))
        self.assertIsNone(check(self.view(tape, 0), expected + 10 ** 9))          # before 15:01 no state exists


if __name__ == "__main__":
    unittest.main()
