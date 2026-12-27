"""pinnacle_g_stretch3_sensex_guardian (23 Dec 2026): Stretch 3 with two more exits on SENSEX options."""
import dataclasses
import json
import random
import re
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from pathlib import Path

import pytest

import teacher_trader as tr
from teacher_trade import (BUYING, CLOSED, GUARDIANS, IST, OPEN, SELL, SENSEX_GUARDIAN, STRATEGIES, CallLevels, Quote,
                           TeacherBook, TeacherTrade, TradeRules, to_tick)

T0 = datetime(2026, 12, 23, 9, 30, tzinfo=IST)
EXPIRY = date(2026, 12, 24)
NEW = TradeRules.from_env({"TE_STRATEGY": SENSEX_GUARDIAN}.get)
OLD = TradeRules.from_env({"TE_STRATEGY": "pinnacle_g_stretch3"}.get)
SAME = dataclasses.replace(NEW, nifty_room="off")       # without the roomier NIFTY lock (test_teacher_room.py)
FAR = CallLevels(D(240), D(240), (D(300),), D(200))
ENGINE = Path(tr.__file__).resolve().parent


def quote(bid, i=0, ltp=None):
    bid = D(str(bid))
    return Quote(T0 + timedelta(seconds=i), D(str(ltp)) if ltp is not None else bid, bid, bid + D("0.10"))


def held(rules=NEW, underlying="SENSEX", fill="240", levels=FAR, cost="2.9", chased=False):
    t = TeacherTrade(levels, rules, T0, expiry=EXPIRY, underlying=underlying)
    t.state = BUYING
    if chased:                          # bought above the band, up to halfway to T1
        t.band_high = D(fill)
    t.bought(min(D(fill), t.band_high), T0, D(cost))
    return t


def walk(t, bids, oi=0):
    for i, b in enumerate(bids, 1):
        if any(a.kind == SELL for a in t.on_quote(quote(b, i), oi)):
            return D(str(b))
    return None


# ============================================================================= the profile
# Every Stretch 3 trader test (lots, cash, wallet, cutoffs, protection) runs here once more under the new name.
from tests import test_teacher_trader as base  # noqa: E402
from tests.test_teacher_trader import (  # noqa: E402,F401
    test_stretch_cash_boundary, test_stretch_entry_cutoff_during_broker_checks,
    test_stretch_entry_cutoff_preserves_position_and_protection, test_stretch_profile,
    test_stretch_size_stop_and_exit, test_stretch_unused_seed_then_surplus_and_loss_carry)


@pytest.fixture(autouse=True)
def the_new_name(monkeypatch):
    monkeypatch.setattr(base, "STRETCH", TradeRules(strategy=SENSEX_GUARDIAN))


def test_none_of_them_is_missing():
    assert {n for n in dir(base) if n.startswith("test_stretch")} <= set(globals())


def test_everything_else_is_stretch_3():
    assert SENSEX_GUARDIAN == "pinnacle_g_stretch3_sensex_guardian" and SENSEX_GUARDIAN in STRATEGIES
    assert dataclasses.replace(NEW, strategy=OLD.strategy, nifty_room="off", sensex_lots=None, sensex_paper=False,
                               loss_two=False) == OLD and NEW.t1_lock
    assert (NEW.loss_two, OLD.loss_two) == (True, False)              # test_teacher_close_cash_lots.py
    assert (NEW.sensex_paper, OLD.sensex_paper) == (True, False)      # test_teacher_sensex_paper.py
    assert (NEW.sensex_lots, OLD.sensex_lots) == (1, None)            # test_teacher_day_terms.py
    assert (NEW.nifty_room, OLD.nifty_room) == ("on", "off")          # the roomier NIFTY lock
    for name in ("smarter", "pinnacle", "stretch3", "max_entry_lots"):
        assert getattr(NEW, name) == getattr(OLD, name)
    assert NEW.max_entry_lots == 3 and not TradeRules(strategy="pinnacle_g").stretch3
    env = {"TE_PAPER_WALLET": "15000", "TE_MODE": "real"}
    assert (tr.TraderSettings.from_env({**env, "TE_STRATEGY": f" {SENSEX_GUARDIAN.upper()} "}.get)
            == tr.TraderSettings.from_env({**env, "TE_STRATEGY": OLD.strategy}.get))
    assert not TradeRules.from_env({"TE_STRATEGY": SENSEX_GUARDIAN, "TE_T1_LOCK": "off"}.get).t1_lock
    for bad in ({"guard_arm": D(0)}, {"guard_keep": D(1)}, {"guard_keep": D(0)}, {"guard_oi_exit": D(0)}, {"lots": 2}):
        with pytest.raises(ValueError):
            TradeRules(strategy=SENSEX_GUARDIAN, **bad)


def test_no_code_asks_for_the_old_name_alone():
    """A comparison with one Stretch 3 name would quietly leave the other without that rule."""
    for f in ENGINE.glob("teacher_*.py"):
        assert not re.search(r"[!=]=\s*(PINNACLE_G_STRETCH3|SENSEX_GUARDIAN|[\"']pinnacle_g_stretch3)", f.read_text(encoding="utf8")), f
    task = (ENGINE.parent / "scripts/teacher_trader_task.ps1").read_text(encoding="utf8")
    assert set(re.findall(r'"([^"]+)"', re.search(r"ValidateSet\((.*?)\)\]\[string\]\$Strategy", task)[1])) == set(STRATEGIES)
    pin = re.search(r"Arguments -match '([^']+)'", task)[1]             # restart and check read the pinned name back
    assert re.search(pin, f"--program trader --strategy {SENSEX_GUARDIAN}")[1] == SENSEX_GUARDIAN


def test_only_sensex():
    book = TeacherBook(SAME)
    a, _ = book.admit("a", "S", FAR, T0, expiry=EXPIRY, underlying="SENSEX")
    b, _ = book.admit("b", "N", FAR, T0, expiry=EXPIRY, underlying="NIFTY")
    c, _ = book.replace("a", "c", "S", FAR, T0, expiry=EXPIRY, reason="x", underlying="SENSEX")
    assert a.guardian and c.guardian and not b.guardian and b.t1_lock and not a.t1_lock
    for s in STRATEGIES:
        if s not in GUARDIANS:
            assert not TeacherTrade(FAR, TradeRules(strategy=s), T0, expiry=EXPIRY, underlying="SENSEX").guardian


# ============================================================================= the lock
def test_the_lock_starts_at_20_points_and_holds_half():
    t = held()
    assert t.stop == 210 and walk(t, ["259.95"]) is None and t.stop == 210
    assert walk(t, ["260"]) is None and (t.stop, t.stop_reason) == (250, "guardian")
    assert walk(t, ["255"]) is None and t.stop == 250                   # never down
    assert walk(t, ["261.55"]) is None and t.stop == D("250.80")        # half of 21.55, up to the tick
    assert walk(t, ["250.80"]) == D("250.80") and t.end_reason == "guardian"


def test_the_two_trades_of_23_december():
    lv = CallLevels(D(240), D(240), (D(300),), D(200))
    t = held(fill="245.25", levels=lv, chased=True)
    assert walk(t, ["270.65", "257.95"]) == D("257.95") and t.end_reason == "guardian"
    old = held(OLD, fill="245.25", levels=lv, chased=True)
    assert walk(old, ["270.65", "257.95", "284.4", "230", "210"]) == 210 and old.end_reason == "stop_raised"
    t = held(levels=CallLevels(D(235), D(235), (D(300),), D(200)))
    assert walk(t, ["261.55", "250.75"]) == D("250.75")


def test_the_lock_needs_the_price_above_the_level_and_never_sells_by_itself():
    t = held()
    assert not t.on_quote(quote(262, 1, ltp=250)) and t.stop == 210     # last trade still below 251
    assert not t.on_quote(quote(250, 2, ltp=262)) and t.stop == 210     # and now the bid
    assert walk(t, ["256"]) is None and t.stop == 251                   # back above it: set from the best bid


def test_the_floor_above_costs_and_the_usual_protection_take_over():
    t = held(cost="14")
    assert walk(t, ["260"]) is None and t.stop == D("254.05")
    t = held()                                                          # D is 60: protection from 288
    assert walk(t, ["287.95"]) is None and t.stop == 264 and t.stop_reason == "guardian"
    assert walk(t, ["288"]) is None and t.stop == 282 and t.stop_reason == "protected"


# ============================================================================= the open interest exit
def test_the_open_interest_exit_at_12_points_or_d_when_smaller():
    assert walk(held(), ["228.05"], -1) is None
    t = held()
    assert walk(t, ["228"], -1) == 228 and t.end_reason == "oi_exit"
    assert walk(held(), ["228", "211"], 0) is None and walk(held(), ["228", "211"], 1) is None
    assert walk(held(OLD), ["228", "211"], -1) is None
    near = CallLevels(D(300), D(300), (D(310),), D(260))
    for rules in (NEW, OLD):
        assert walk(held(rules, fill="300", levels=near), ["290.05"], -1) is None
        assert walk(held(rules, fill="300", levels=near), ["290"], -1) == 290


# ============================================================================= against a second description
def reference(fill, cost, t1, stop, path, guard):
    """Both strategies on SENSEX written again from their descriptions: (sale index, reason, stops)."""
    d, floor, peak, why, stops = t1 - fill, fill + max(D(2), cost + D("0.05")), fill, "stop", []
    for i, (bid, ltp, oi) in enumerate(path):
        if ltp <= stop:
            return i, why, stops
        peak = max(peak, bid)
        if oi < 0 and fill - bid >= (min(d, D(12)) if guard else d):
            return i, "oi_exit", stops
        if peak >= fill + d * D("0.8") and peak > floor:
            level = to_tick(max(floor, peak - d / 10), D("0.05"))
            if level > stop:
                if min(bid, ltp) <= level:
                    return i, "crossed_on_raise", stops
                stop, why = level, "protected"
        elif guard and peak >= fill + 20:
            level = to_tick(max(floor, fill + (peak - fill) / 2), D("0.05"), up=True)
            if stop < level < min(bid, ltp):
                stop, why = level, "guardian"
        stops.append(stop)
    return None, None, stops


def random_trade(rnd):
    entry, d = D(rnd.randrange(60, 400)), D(rnd.choice([5, 10, 15, 20, 25, 26, 30, 40, 50, 60, 90]))
    lv = CallLevels(entry, entry, (entry + d, entry + 2 * d), max(D(1), entry - rnd.choice([15, 25, 40, 55])))
    fill = entry + D(rnd.randrange(0, max(1, int(d * 10)))) / 20
    x, path, signals = fill, [], rnd.choice([[-1, -1, 0, 1, 1, 1, 1, 1], [0, 1]])
    for _ in range(rnd.randrange(30, 200)):
        jump = rnd.choice([-12, 12]) if rnd.random() < .04 else 0       # a price can skip a level
        x = max(D("0.05"), x + jump + D(rnd.randrange(-60, 64)) / 20)
        path.append((to_tick(x, D("0.05")), to_tick(max(D("0.05"), x + D(rnd.randrange(-80, 81)) / 20), D("0.05")),
                     rnd.choice(signals)))
    return lv, fill, D(rnd.randrange(5, 400)) / 100, path


def drive(rules, underlying, lv, fill, cost, path, rnd=None):
    t = held(rules, underlying, fill, lv, cost)
    stops = []
    for i, (bid, ltp, oi) in enumerate(path):
        before = t.stop
        if any(a.kind == SELL for a in t.on_quote(quote(bid, i, ltp), oi)):
            return (i, t.end_reason, stops), t
        assert t.stop >= before
        stops.append(t.stop)
        if rnd is not None and rnd.random() < .15:                      # a restart at any point changes nothing
            snap = json.loads(json.dumps(t.snapshot()))
            t = TeacherTrade(lv, rules, T0, expiry=EXPIRY, underlying=underlying)
            t.restore(snap)
    return (None, None, stops), t


@pytest.mark.parametrize("seed", range(40))
def test_random_paths(seed):
    rnd = random.Random(seed)
    for _ in range(25):
        lv, fill, cost, path = random_trade(rnd)
        fill = min(fill, held(levels=lv, fill="9999").entry)
        stop0 = NEW.initial_stop(fill, lv.stop)
        for rules, guard in ((NEW, True), (OLD, False)):
            i, why, stops = reference(fill, cost, lv.targets[0], stop0, path, guard)
            (gi, gwhy, gstops), _ = drive(rules, "SENSEX", lv, fill, cost, path, rnd)
            if why == "stop" and stop0 != lv.stop:
                why = "stop_raised"
            assert (gi, gwhy, gstops) == (i, why, stops)
        # NIFTY and anything else: the SENSEX exits change nothing, saved the same way
        for under in ("NIFTY", ""):
            (a, x), (b, y) = drive(SAME, under, lv, fill, cost, path), drive(OLD, under, lv, fill, cost, path)
            assert a == b and x.history == y.history and x.snapshot() == y.snapshot()


def test_the_random_paths_reach_every_exit():
    seen = {"guardian": 0, "oi_exit": 0, "protected": 0, "crossed_on_raise": 0, "stop_raised": 0}
    rnd = random.Random(7)
    for _ in range(600):
        lv, fill, cost, path = random_trade(rnd)
        why = drive(NEW, "SENSEX", lv, fill, cost, path)[0][1]
        if why in seen:
            seen[why] += 1
    assert min(seen.values()) >= 5, seen


def test_a_trade_opened_under_stretch_3_continues_under_the_guardian_and_back():
    old = held(OLD)
    walk(old, ["270", "258"])
    t = TeacherTrade(FAR, NEW, T0, expiry=EXPIRY, underlying="SENSEX")
    t.restore(json.loads(json.dumps(old.snapshot())))
    assert t.stop == 210 and walk(t, ["258"]) is None and t.stop == 255  # from the saved best bid
    back = TeacherTrade(FAR, OLD, T0, expiry=EXPIRY, underlying="SENSEX")
    back.restore(json.loads(json.dumps(t.snapshot())))
    assert back.stop == 255 and back.state == OPEN and walk(back, ["255"]) == 255


# ============================================================================= in the trader
@pytest.mark.parametrize("mode", ["paper", "real"])
def test_the_trader_moves_zerodhas_stop_survives_a_restart_and_reports(tmp_path, mode):
    from tests.test_teacher_trader import FakeKite, World, _kb, contract, run
    fake = FakeKite() if mode == "real" else None
    kw = {"mode": "real", "broker": _kb(fake)} if fake else {}
    w = World(tmp_path, rules=NEW, wallet=D(25000), **kw)

    async def sensex(*_, **__):
        return contract(underlying="SENSEX", strike=85000)      # (the fake account knows one exchange)

    def prepare():
        w.trader.oi_signal = lambda live, at: 0
        w.trader.index_history.entry = lambda *a: type("X", (), dict(skip=False, single=True, reason="test"))()
        w.trader.instruments.resolve = sensex
    prepare()
    w.post(1, "BUY SENSEX 85000 CE 22 DEC @95 TARGET 150/200 SL 60")

    def at_kite():
        return None if fake is None else fake.orders_[w.live().stop_order]["trigger_price"]

    async def go():
        await w.poll()
        await w.tick(97, bid=96.5, ask=97)
        e = w.live().trade.entry                                        # 97 on paper, 98 at the test broker
        first = w.live().trade.stop
        await w.tick(116, bid=116, ask=116.1)
        assert w.live().trade.stop == first and at_kite() in (None, first)
        await w.tick(120, bid=120, ask=120.1)
        want = e + (120 - e) / 2
        assert (w.live().trade.stop, w.live().trade.stop_reason) == (want, "guardian") and at_kite() in (None, want)
        w.trader = w.make(_kb(fake) if fake else None)
        prepare()
        w.trader.ensure_day(w.now.date())
        assert w.live().trade.guardian and w.live().trade.stop == want
        await w.tick(124, bid=124, ask=124.1)
        want = e + (124 - e) / 2
        assert w.live().trade.stop == want and at_kite() in (None, want)
        if mode == "paper":
            await w.tick(109, bid=109, ask=109.1)
            assert w.live().trade.state == CLOSED and w.live().trade.end_reason == "guardian"
            assert any("Exit SENSEX guardian stop triggered (SL ₹110.50)" in x for x in w.texts())
            assert "(SENSEX guardian stop)" in w.trader.report_text(w.now.date())
    run(go())
