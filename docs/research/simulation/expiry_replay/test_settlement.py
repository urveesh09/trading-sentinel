"""Opt-in late calendar and cash settlement of an expiring option (trade-bar lane)."""
from contextlib import closing
from copy import deepcopy
from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import sqlite3

from .audit import audit_bars
from .bar_replay import BarRules, simulate
from .bar_snapshot import snapshot
from .bars import BarSession, BarTape, INTERVAL
from .engine import Intent, Settings
from .evidence import Calendar, File, Settlement, Tariff
from .test_engine import FEE
from .workflow import RESEARCH, digest, execute, plan_at, write_new

DAY = "2026-11-05"
# Synthetic seconds, minute bars. CAL: decisions at 120 and 180, a buy decided at 120 fills on the
# bar at 180, one exit decision at 240, a sale can fill on the bar at 300 (flat 300, last fill 359).
CAL = Calendar(1, 5, 120, 200, 300, 359)
# CAL3 leaves the usual one-minute headroom after flat, so the default (non-settling) lane runs too.
CAL3 = Calendar(1, 5, 120, 500, 600, 719)
XFEE = replace(FEE, exercise_rate=.005, exercise_fixed=15)     # FEE: fixed 20, buy 1%, sell 2%, lot 10
OFFICIAL = Settlement(10_300, "synthetic official value")        # Rs 103.00; a Rs 100 call is 300 paise in
RULES = BarRules(60, 1, cash_settle=True)
CFG = Settings(0, hold=3600, ttl=60, stop_percent=100, target_percent=None)
TICK = 5


def fixture(path, *, side="CE", strike=100.0, price=None, volume_until=10**6, dead=(), clock0=0, bars=range(0, 360, 60),
            calendar=CAL, settlement=OFFICIAL, tariff=XFEE):
    price = price or (lambda t: 1.05 if t < 130 else 1.20)
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("""CREATE TABLE candles(kind TEXT, underlying TEXT, expiry TEXT, strike REAL,
                     opt TEXT, interval TEXT, datetime TEXT, open REAL, high REAL, low REAL,
                     close REAL, volume REAL)""")
        for t in bars:
            at = clock0 + t
            stamp = f"{DAY} {at // 3600:02d}:{at // 60 % 60:02d}:{at % 60:02d}"
            conn.execute("INSERT INTO candles VALUES ('index','SENSEX','',0,'',?,?,?,?,?,?,0)",
                         (INTERVAL[60], stamp, 100 + t, 100 + t, 100 + t, 100 + t))
            p = price(t)
            conn.execute("INSERT INTO candles VALUES ('option','SENSEX',?,?,?,?,?,?,?,?,?,?)",
                         (DAY, strike, side, INTERVAL[60], stamp, p, p, p, p, int(t < volume_until and t not in dead)))
    return BarSession(DAY, "SENSEX", 10, TICK, "synthetic fixture", 60, 0, None, calendar, tariff,
                      File(path, digest(path)), settlement=settlement)


def buy_at(*clocks, limit=125):
    return lambda view: Intent(next(iter(view.options)), limit, "fixture") if view.clock in clocks else None


def early_at(clock):
    return lambda view, intent, started: "FV_EXIT" if view.clock == clock else None


class CashSettlement(TestCase):
    def setUp(self):
        folder = TemporaryDirectory(dir=RESEARCH)
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.n = 0

    def tape(self, **kw):
        self.n += 1
        return BarTape(fixture(self.folder / f"bars{self.n}.sqlite", **kw))

    def tape3(self, **kw):
        return self.tape(calendar=CAL3, bars=range(0, 720, 60), **kw)

    def run_it(self, tape, enter=None, rules=RULES, cfg=CFG, **kw):
        row = simulate(tape, cfg, rules, enter or buy_at(120), period=60, **kw)
        audit_bars(tape, cfg, rules, row)
        return row

    # ------------------------------------------------------------------ money by hand
    def test_in_the_money_call_settles_at_intrinsic_value_with_exercise_costs(self):
        row = self.run_it(self.tape())
        buy, settle = row["orders"]
        premium = 125 * 10                                  # next bar open 1.20 + one tick, lot 10
        buy_fee = 20 + round(premium * .01)
        gross = (10_300 - 10_000) * 10
        cost = 15 + round(gross * .005)
        self.assertEqual((buy["side"], buy["proxy_open"], buy["premium"], buy["fees"]),
                         ("BUY", 180, premium, buy_fee))
        self.assertEqual((settle["side"], settle["premium"], settle["fees"], settle["reason"]),
                         ("SETTLE", gross, cost, "SETTLE"))
        self.assertEqual(row["realized_net"], gross - cost - premium - buy_fee)
        self.assertEqual(row["cash"], 3_000_000 + row["realized_net"])
        self.assertEqual(row["open_lots"], 0)
        self.assertEqual(row["gross_premium_flow"], gross - premium)
        self.assertEqual(row["total_fees"], buy_fee + cost)

    def test_put_in_the_money(self):
        row = self.run_it(self.tape(side="PE", strike=105.0))
        gross = (10_500 - 10_300) * 10
        self.assertEqual(row["orders"][1]["premium"], gross)
        self.assertEqual(row["orders"][1]["fees"], 15 + round(gross * .005))

    def test_worthless_option_costs_nothing_and_loses_the_whole_stake(self):
        row = self.run_it(self.tape(strike=110.0))           # call struck at 110, settles at 103
        buy, settle = row["orders"]
        self.assertEqual((settle["premium"], settle["fees"]), (0, 0))
        self.assertEqual(row["realized_net"], -(buy["premium"] + buy["fees"]))
        self.assertEqual(row["final_risk"]["gross_lot_loss"], buy["premium"] + buy["fees"])
        put = self.run_it(self.tape(side="PE", strike=95.0))
        self.assertEqual((put["orders"][1]["premium"], put["orders"][1]["fees"]), (0, 0))

    def test_exactly_at_the_money_is_worthless(self):
        row = self.run_it(self.tape(strike=103.0))
        self.assertEqual((row["orders"][1]["premium"], row["orders"][1]["fees"]), (0, 0))

    def test_tiny_intrinsic_value_can_cost_more_than_it_pays(self):
        row = self.run_it(self.tape(strike=102.99))          # one paisa in the money
        settle = row["orders"][1]
        self.assertEqual((settle["premium"], settle["fees"]), (10, 15))
        buy_fee = 20 + round(125 * 10 * .01)
        self.assertEqual(row["cash"], 3_000_000 - (125 * 10 + buy_fee) + 10 - 15)
        self.assertEqual(row["realized_net"], 10 - 15 - (125 * 10 + buy_fee))

    # ------------------------------------------------------------------ held to settlement
    def test_no_mark_stop_in_settlement_mode_but_the_default_lane_still_stops(self):
        collapse = lambda t: 1.05 if t < 130 else 1.20 if t < 240 else .60    # noqa: E731
        held = self.run_it(self.tape3(price=collapse))
        self.assertEqual([o["side"] for o in held["orders"]], ["BUY", "SETTLE"])
        stop_cfg = Settings(0, hold=3600, ttl=60, stop_percent=35, target_percent=None)
        stopped = self.run_it(self.tape3(price=collapse), rules=BarRules(60, 1), cfg=stop_cfg)
        self.assertEqual([o["reason"] for o in stopped["orders"]][1], "NET_STOP")

    def test_the_default_book_is_untouched_by_a_settlement_value_or_exercise_fields(self):
        cfg = Settings(0, hold=120, ttl=60)
        with_fields = self.tape3()
        plain = simulate(with_fields, cfg, BarRules(60, 1), buy_at(120), period=60)
        bare = BarTape(fixture(self.folder / "bare.sqlite", settlement=None, tariff=FEE,
                               calendar=CAL3, bars=range(0, 720, 60)))
        again = simulate(bare, cfg, BarRules(60, 1), buy_at(120), period=60)
        self.assertEqual(plain, again)
        audit_bars(with_fields, cfg, BarRules(60, 1), plain)
        self.assertEqual([o["side"] for o in plain["orders"]], ["BUY", "SELL"])

    # ------------------------------------------------------------------ early sale paths
    def test_requested_early_sale_fills_at_the_next_open_and_is_not_settled(self):
        row = self.run_it(self.tape(), exit_policy=early_at(240))
        buy, sale = row["orders"]
        self.assertEqual((sale["side"], sale["reason"], sale["proxy_open"]), ("SELL", "FV_EXIT", 300))
        price = 115 * 10                                       # open 1.20 less one tick (floor), lot 10
        self.assertEqual(sale["premium"], price)
        self.assertEqual(sale["fees"], 20 + round(price * .02))
        self.assertNotIn("EXIT_NONFILL_SETTLED", row["attempts"])

    def test_early_sale_without_a_later_fill_settles(self):
        row = self.run_it(self.tape(volume_until=300), exit_policy=early_at(240))   # the 300 bar has no volume
        self.assertEqual([o["side"] for o in row["orders"]], ["BUY", "SETTLE"])
        self.assertEqual(row["attempts"]["EXIT_NONFILL_SETTLED"], 1)
        self.assertTrue(row["trace"][0]["exit"]["unfilled"])
        self.assertNotIn("UNRESOLVED_EXIT", row["attempts"])

    def test_one_position_stops_a_second_purchase_after_the_early_sale(self):
        cfg = replace(CFG, cooldown=0)
        enter = buy_at(120, 300)                       # sale fills on the bar at 300, then 300 may buy again
        many = self.run_it(self.tape3(), enter=enter, cfg=cfg, exit_policy=early_at(240))
        one = self.run_it(self.tape3(), enter=enter, cfg=cfg, exit_policy=early_at(240),
                          rules=replace(RULES, one_position=True))
        self.assertEqual([o["side"] for o in many["orders"]], ["BUY", "SELL", "BUY", "SETTLE"])
        self.assertEqual([o["side"] for o in one["orders"]], ["BUY", "SELL"])
        # a nonfill lets a later decision try again, with the same rule
        retry = self.run_it(self.tape3(dead=(180,)), enter=buy_at(120, 180), cfg=cfg,
                            rules=replace(RULES, one_position=True))
        self.assertEqual(retry["attempts"].get("ENTRY_NONFILL"), 1)
        self.assertEqual([o["side"] for o in retry["orders"]], ["BUY", "SETTLE"])

    # ------------------------------------------------------------------ refusals and tampering
    def test_prerequisites(self):
        with self.assertRaisesRegex(ValueError, "settlement value"):
            simulate(self.tape(settlement=None), CFG, RULES, buy_at(120), period=60)
        with self.assertRaisesRegex(ValueError, "flat clock"):
            simulate(self.tape(), replace(CFG, hold=60), RULES, buy_at(120), period=60)
        with self.assertRaises(ValueError):
            BarRules(60, 1, cash_settle=1)
        with self.assertRaises(ValueError):
            BarRules(60, 1, one_position="yes")
        with self.assertRaises(ValueError):
            Settlement(0, "x")
        with self.assertRaises(ValueError):
            Tariff(20, .01, .02, 10, "x", exercise_fixed=21)           # above the per-order fixed charge
        with self.assertRaises(ValueError):
            Tariff(20, .01, .02, 10, "x", exercise_rate=1.5)

    def test_audit_rejects_a_tampered_settlement(self):
        tape = self.tape()
        row = simulate(tape, CFG, RULES, buy_at(120), period=60)
        audit_bars(tape, CFG, RULES, row)
        for field, value in (("premium", 3001), ("fees", 29), ("strike", 10_001), ("settlement", 10_301)):
            bad = deepcopy(row)
            bad["orders"][1][field] = value
            with self.assertRaises(ValueError, msg=field):
                audit_bars(tape, CFG, RULES, bad)
        bad = deepcopy(row)
        bad["orders"][1]["side"] = "SELL"
        with self.assertRaises(ValueError):
            audit_bars(tape, CFG, RULES, bad)
        with self.assertRaises(ValueError):                              # the other rule cannot audit it
            audit_bars(tape, CFG, BarRules(60, 1), row)
        thin = self.tape(volume_until=300)
        unmarked = simulate(thin, CFG, RULES, buy_at(120), period=60, exit_policy=early_at(240))
        audit_bars(thin, CFG, RULES, unmarked)
        del unmarked["trace"][0]["exit"]["unfilled"]
        with self.assertRaises(ValueError):
            audit_bars(thin, CFG, RULES, unmarked)

    # ------------------------------------------------------------------ the real 15:00-15:30 calendar
    def test_late_calendar_preset(self):
        cal = Calendar.late_expiry()
        self.assertEqual((cal.entry_open, cal.entry_end, cal.flat, cal.last_sale),
                         (54_000, 55_740, 55_740, 55_799))
        self.assertEqual(Calendar().flat, 15 * 3600 + 13 * 60)          # the default calendar is untouched

    def late_tape(self, **kw):
        kw.setdefault("price", lambda t: 1.20 if t < 1740 else 1.35)
        return self.tape(clock0=54_000, bars=range(0, 1800, 60), calendar=Calendar.late_expiry(), **kw)

    def test_last_decision_1528_fills_on_the_1529_bar_and_settles(self):
        row = self.run_it(self.late_tape(), enter=buy_at(55_680, limit=140))
        buy, settle = row["orders"]
        self.assertEqual((buy["decision"], buy["proxy_open"], settle["decision"]), (55_680, 55_740, 55_740))
        self.assertEqual(buy["premium"], 140 * 10)                        # 1.35 = 27 ticks, plus one tick
        self.assertEqual(settle["premium"], 3000)

    def test_no_decision_at_1529_and_no_fill_without_the_last_bar(self):
        enter = lambda v: Intent(next(iter(v.options)), 140, "late") if v.clock >= 55_680 else None   # noqa: E731
        row = self.run_it(self.late_tape(), enter=enter)
        self.assertEqual([t["decision"] for t in row["trace"]], [55_680])  # 15:29:00 is not a decision clock
        none = self.run_it(self.late_tape(volume_until=1740), enter=buy_at(55_680, limit=140))
        self.assertEqual(none["orders"], [])                              # the 15:29 bar has no volume
        self.assertEqual(none["attempts"], {"ENTRY_NONFILL": 1})

    def test_decision_clocks_cover_the_whole_window(self):
        clocks = []
        simulate(self.late_tape(), CFG, RULES, lambda v: clocks.append(v.clock), period=60)
        self.assertEqual((clocks[0], clocks[-1], len(clocks)), (54_000, 55_680, 29))

    # ------------------------------------------------------------------ the workflow path
    def test_manifest_round_trip_and_audited_run(self):
        session = fixture(self.folder / "bars.sqlite")
        mirror = self.folder / "mirror.sqlite"
        sha = snapshot(self.folder / "bars.sqlite", mirror, [("SENSEX", DAY)], 60)
        manifest = asdict(replace(session, database=File(mirror, sha)))
        manifest["database"]["path"] = mirror.name
        write_new(self.folder / "session.json", manifest | {"format": "breeze-sqlite-v1"})
        read = BarSession.read(self.folder / "session.json")
        self.assertEqual((read.settlement, read.tariff.exercise_fixed, read.tariff.exercise_rate),
                         (OFFICIAL, 15, .005))
        (self.folder / "rules.py").write_text(
            "from docs.research.simulation.expiry_replay.engine import Intent\n"
            "def make_bar_entry(params):\n"
            "    return lambda view: Intent(next(iter(view.options)), 125, 'x') if view.clock == 120 else None\n",
            encoding="utf-8")
        spec = dict(family="settle", registration="isolated fixture", sessions=["session.json"],
                    arms={"hold": {"policy": "rules.py", "schedule": {"period": 60}, "settings": asdict(CFG),
                                   "bar_rules": dict(feature_seconds=60, slippage_ticks=1, cash_settle=True)}})
        write_new(self.folder / "study.json", spec)
        result, = execute(plan_at(self.folder / "study.json")).values()
        self.assertEqual([o["side"] for o in result["orders"]], ["BUY", "SETTLE"])
        self.assertEqual(result["fidelity"], "TRADE_BAR_PROXY")

    def test_old_manifests_without_the_new_fields_still_read(self):
        session = fixture(self.folder / "bars.sqlite", settlement=None, tariff=FEE)
        manifest = asdict(session)
        manifest["database"]["path"] = "bars.sqlite"
        for key in ("exercise_rate", "exercise_fixed"):
            del manifest["tariff"][key]
        del manifest["settlement"]
        write_new(self.folder / "old.json", manifest | {"format": "breeze-sqlite-v1"})
        old = BarSession.read(self.folder / "old.json")
        self.assertEqual((old.settlement, old.tariff), (None, FEE))
        self.assertEqual(FEE.exercise(10_000), 0)
