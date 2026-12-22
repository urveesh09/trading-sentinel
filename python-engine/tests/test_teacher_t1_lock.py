"""TE_T1_LOCK (22 Dec 2026): the NIFTY trail that gives a trade room once the first target is reached."""
import json
import random
from datetime import date, datetime, timedelta
from decimal import Decimal as D

import pytest

from teacher_trade import (BUYING, CLOSED, IST, OPEN, SELL, CallLevels, Quote,
                           TeacherBook, TeacherTrade, TradeRules, to_tick)

T0 = datetime(2026, 12, 23, 10, 0, tzinfo=IST)
EXPIRY = date(2026, 12, 29)
ON = TradeRules(strategy="pinnacle_g_stretch3", t1_lock=True)
OFF = TradeRules(strategy="pinnacle_g_stretch3")
LEVELS = CallLevels(D(50), D(50), (D(60), D(70), D(80)), D(25))


def quote(bid, i=0, ltp=None):
    bid = D(str(bid))
    return Quote(T0 + timedelta(seconds=i), D(str(ltp)) if ltp is not None else bid, bid, bid + D("0.10"))


def held(rules=ON, underlying="NIFTY", fill="53.55", levels=LEVELS, cost="0.8"):
    t = TeacherTrade(levels, rules, T0, expiry=EXPIRY, underlying=underlying)
    t.state = BUYING
    t.bought(min(D(fill), t.band_high), T0, D(cost))
    return t


def walk(t, bids):
    for i, b in enumerate(bids, 1):
        for a in t.on_quote(quote(b, i)):
            if a.kind == SELL:
                return D(str(b))
    return None


def test_the_owners_example():
    t = held()                                      # D = 6.45: protection from 58.71
    assert walk(t, ["58.70"]) is None and t.stop == 25 + 5
    assert walk(t, ["58.75"]) is None
    assert t.stop == D("57.25") and t.old_stop == D("58.10")       # 1.50 wide, was 0.645
    assert walk(t, ["57.90"]) is None and t.old_exit == D("57.90")  # the old trail is out here
    assert walk(t, ["60.00"]) is None and t.stop == D("58.50")     # T1: held at T1 less 1.50
    assert walk(t, ["61.00"]) is None and t.stop == D("58.50")
    assert walk(t, ["70.70"]) is None and t.stop == D("67.45")     # half of D below the best bid
    assert t.targets_hit == 2 and walk(t, ["67.40"]) == D("67.40") and t.end_reason == "protected"
    assert t.old_exit == D("57.90")                                 # the first one stays


def test_only_nifty_and_only_when_on():
    path = [54, 57, 59, "58.4", 60, 61, "60.2", 63]
    for t in (held(underlying="SENSEX"), held(underlying=""), held(rules=OFF), held(underlying="BANKNIFTY")):
        ref = held(rules=OFF, underlying="")
        assert not t.t1_lock and walk(t, path) == walk(ref, path)
        assert t.history == ref.history and t.old_stop is None and "old_exit" not in t.snapshot()
    assert not held(rules=TradeRules(t1_lock=True)).t1_lock        # classic has its own trail


def test_settings():
    get = {"TE_STRATEGY": "pinnacle_g_stretch3"}
    assert TradeRules.from_env(get.get).t1_lock
    assert not TradeRules.from_env({**get, "TE_T1_LOCK": "off"}.get).t1_lock
    assert not TradeRules.from_env({}.get).t1_lock and not TradeRules().t1_lock
    assert TradeRules.from_env({"TE_T1_LOCK": "on"}.get).t1_lock
    with pytest.raises(ValueError):
        TradeRules.from_env({**get, "TE_T1_LOCK": "maybe"}.get)
    for bad in ({"t1_lock_min": D(0)}, {"t1_lock_trail": D(1)}, {"t1_lock_trail": D(0)}):
        with pytest.raises(ValueError):
            TradeRules(**bad)


def test_the_book_passes_the_underlying():
    book = TeacherBook(ON)
    a, _ = book.admit("a", "NIFTY26D2925500PE", LEVELS, T0, expiry=EXPIRY, underlying="NIFTY")
    b, _ = book.admit("b", "SENSEX26D2483000CE", LEVELS, T0, expiry=EXPIRY, underlying="SENSEX")
    c, _ = book.replace("a", "c", "NIFTY26D2925500PE", LEVELS, T0, expiry=EXPIRY, reason="x", underlying="NIFTY")
    assert a.t1_lock and c.t1_lock and not b.t1_lock


def reference(fill, cost, targets, stop0, bids, *, new):
    """The rule written again from its description. Returns (index of the sale, stops)."""
    gap, floor, stop, peak, stops = targets[0] - fill, fill + max(D(2), cost + D("0.05")), stop0, fill, []
    for i, b in enumerate(bids):
        if b <= stop:
            return i, stops
        peak = max(peak, b)
        if peak >= fill + gap * D("0.8") and peak > floor:
            near = gap / 10
            if new:
                near = max(near, D("1.5"))
                level = peak - near
                if peak >= targets[0]:
                    level = min(level, max(targets[0] - near, peak - gap / 2))
            else:
                level = peak - near
            level = to_tick(max(level, floor), D("0.05"))
            if level > stop:
                if b <= level:
                    return i, stops
                stop = level
        stops.append(stop)
    return None, stops


@pytest.mark.parametrize("seed", range(40))
def test_random_paths_match_the_description_and_the_old_trail(seed):
    rnd = random.Random(seed)
    for _ in range(25):
        entry, d = D(rnd.randrange(20, 250)), D(rnd.choice([4, 5, 8, 10, 15, 20, 30, 45]))
        lv = CallLevels(entry, entry, (entry + d, entry + 2 * d, entry + 3 * d), (entry * D("0.6")).quantize(D(1)))
        fill = entry + D(rnd.randrange(0, int(d * 10))) / 20
        cost = D(rnd.randrange(5, 150)) / 100
        x, bids = fill, []
        for _ in range(rnd.randrange(20, 160)):
            x = max(D("0.05"), x + D(rnd.randrange(-22, 26)) / 20 * (1 + d / 15))
            bids.append(to_tick(x, D("0.05")))
        t, old = held(fill=fill, levels=lv, cost=cost), held(rules=OFF, fill=fill, levels=lv, cost=cost)
        fill = t.entry
        want, stops = reference(fill, cost, lv.targets, t.stop, bids, new=True)
        got, seen = None, []
        for i, b in enumerate(bids):
            before = t.stop
            if any(a.kind == SELL for a in t.on_quote(quote(b, i))):
                got = i
                break
            assert t.stop >= before                     # never down
            seen.append(t.stop)
            if rnd.random() < .2:                       # a restart at any point changes nothing
                snap = json.loads(json.dumps(t.snapshot()))
                t = TeacherTrade(lv, ON, T0, expiry=EXPIRY, underlying="NIFTY")
                t.restore(snap)
        assert (got, seen) == (want, stops)
        sale = walk(old, bids[:len(bids) if got is None else got + 1])
        if old.end_reason in ("protected", "crossed_on_raise"):
            assert t.old_exit == sale                   # what the report compares with is the real old trail
        else:
            assert t.old_exit is None


def test_a_snapshot_from_before_the_release_still_loads():
    t = held()
    walk(t, ["58.75"])
    snap = t.snapshot()
    del snap["old_stop"], snap["old_exit"]
    again = TeacherTrade(LEVELS, ON, T0, expiry=EXPIRY, underlying="NIFTY")
    again.restore(snap)
    assert again.state == OPEN and again.stop == t.stop and walk(again, ["60.00"]) is None
    assert again.stop == D("58.50")


# ============================================================================= in the trader
@pytest.mark.parametrize("mode", ["paper", "real"])
def test_the_trader_uses_it_survives_a_restart_and_reports_the_old_trail(tmp_path, mode):
    import dataclasses

    from tests.test_teacher_trader import SMARTER, FakeKite, World, _kb, run
    fake = FakeKite() if mode == "real" else None
    kw = {"mode": "real", "broker": _kb(fake)} if fake else {}
    w = World(tmp_path, rules=dataclasses.replace(SMARTER, t1_lock=True), **kw)
    w.trader.oi_signal = lambda live, at: 0
    w.post(1, "BUY NIFTY 26000 CE 22 DEC @95 TARGET 110/130 SL 80")

    def at_kite():
        return None if fake is None else fake.orders_[w.live().stop_order]["trigger_price"]

    async def go():
        await w.poll()
        await w.tick(97, bid=96.5, ask=97)
        await w.tick(108, bid=108, ask=108.1)                  # D is 13: 80% is 107.4
        assert w.live().trade.stop == D("106.5") and at_kite() in (None, D("106.5"))
        await w.tick(106.6, bid=106.6, ask=106.7)              # the old trail (106.70) sold here
        await w.tick(116, bid=116, ask=116.1)                  # past T1: half of D below the best bid
        want = 116 - (110 - w.live().trade.entry) / 2          # paper buys at 97, the test broker at 98
        assert w.live().trade.stop == want == (D("109.5") if mode == "paper" else 110)
        assert at_kite() in (None, want)
        w.trader = w.make(_kb(fake) if fake else None)
        w.trader.oi_signal = lambda live, at: 0
        w.trader.ensure_day(w.now.date())
        assert w.live().trade.t1_lock and w.live().trade.stop == want
        assert w.live().trade.old_exit == D("106.6")
        if mode == "paper":
            await w.tick(120, bid=120, ask=120.1)
            await w.tick(113, bid=113, ask=113.1)              # stop 113.50
            assert w.live().trade.state == CLOSED
            text = w.trader.report_text(w.now.date())
            assert "old trail: about ₹106.60, so the new one made ₹416.00 more" in text
            assert "before charges: ₹416.00 on 1 trade." in text
    run(go())
