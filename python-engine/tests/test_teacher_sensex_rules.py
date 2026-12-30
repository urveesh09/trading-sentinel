"""The two SENSEX strategies of 28 Dec 2026, on paper in the evening check: the main one (second chance) and its shadow
(Start_I): three and two lots inside the day's limit."""
import asyncio
import json
import tempfile
from datetime import timedelta
from decimal import Decimal as D
from pathlib import Path
from types import SimpleNamespace

import pytest

import teacher_daycheck as dc
import teacher_sensex_rules as sx
import teacher_trade
import teacher_trader as tr
from teacher_trade import MOVE_STOP, OPEN, SENSEX_GUARDIAN, SET_STOP, START_II, CallLevels, Quote, TeacherTrade, TradeRules
from tests.test_teacher_daycheck import at, ledgers, packet, quiet  # noqa: F401 (quiet: a fixture)
from tests.test_teacher_sensex_paper import POSTS, STOKEN, archive, paper  # noqa: F401 (paper: a fixture)
from tests.test_teacher_trader import CH, EXP, T0

RULES = TradeRules.from_env({"TE_STRATEGY": SENSEX_GUARDIAN}.get)


def held(name=sx.MAIN, *, entry=100, sl=85, t1=140, underlying="SENSEX", cost=1, least=None):
    """A bought trade; name None: the live trader's own."""
    kind = TeacherTrade if name is None else sx.trade_class(name)
    t = kind(CallLevels(D(entry), D(entry), (D(t1), D(t1 + 20)), D(sl)), RULES, T0, expiry=EXP, underlying=underlying)
    t.on_quote(Quote(T0, D(entry), D(entry), D(entry)))
    first, = t.bought(D(entry), T0, cost=D(cost), least_stop=least)
    assert first.kind == SET_STOP and first.price == t.stop
    return t


def see(t, px, *, minutes=1.0, bid=None, oi=0):
    return t.on_quote(Quote(T0 + timedelta(minutes=minutes), D(str(px)), D(str(px if bid is None else bid)), D(str(px))), oi)


# ============================================================================= the second chance
@pytest.mark.parametrize("sl,stop", [(85, 85), (60, 70)])
def test_the_first_stop_is_start_is_and_the_emergency_stop_is_known(sl, stop):
    t = held(sl=sl)
    assert t.stop == held(None, sl=sl).stop == stop and t.deepest == 100 - 2 * (100 - sl)


def test_nifty_is_left_alone():
    t, usual = held(underlying="NIFTY"), held(None, underlying="NIFTY")
    assert t.stop == usual.stop == 85 and t.deepest is None
    assert see(t, 85)[0].reason == see(usual, 85)[0].reason == "stop"


def test_the_shadow_is_start_i():
    assert sx.trade_class(sx.SHADOW) is TeacherTrade and sx.trader_class(sx.SHADOW, tr.Trader) is tr.Trader


def touched(**kw):
    t = held(**kw)
    assert see(t, 85.05) == [] and t.touched is None
    assert see(t, 85, minutes=2) == [] and t.state == OPEN and t.touched == T0 + timedelta(minutes=2)
    assert (t.stop, t.stop_reason) == (70, "emergency")               # twice 15 below the buy
    return t


def test_after_the_touch_it_waits_and_sells_back_at_the_buy():
    t = touched()
    assert see(t, 71) == [] and see(t, 101.95) == []                  # the floor above costs: 2 points here
    assert see(t, 103, bid=101.95) == [] and see(t, 102)[0].reason == "second_back"
    t = touched(cost=4)
    assert see(t, 104) == [] and see(t, 104.05)[0].reason == "second_back"


def test_after_the_touch_the_emergency_stop_sells():
    t = touched()
    assert see(t, 70.05) == [] and see(t, 70)[0].reason == "emergency"


def test_a_fall_through_both_at_once_sells_at_once():
    assert see(held(), 70)[0].reason == "emergency"


def test_the_days_limit_holds_the_emergency_stop_up():
    t = held(least=D(78))
    assert (t.stop, t.deepest) == (85, 78)
    assert see(t, 85) == [] and t.stop == 78 and see(t, 78)[0].reason == "emergency"
    near = held(least=D(90))                                          # the limit leaves no room for a second chance
    assert near.stop == 90 and see(near, 90)[0].reason == "day_limit_stop"


def test_it_waits_sixty_minutes_from_the_touch():
    t = touched()
    assert see(t, 90, minutes=61.99) == [] and see(t, 90, minutes=62)[0].reason == "second_late"


def test_open_interest_and_the_square_off_still_sell():
    assert see(touched(), 88, oi=-1)[0].reason == "oi_exit"
    assert see(touched(), 88.05, oi=-1) == []
    t = touched()
    end = T0.replace(hour=15, minute=15)
    assert t.on_quote(Quote(end, D(103), D(103), D(103)), 0)[0].reason == "square_off"


def test_a_missing_price_changes_nothing():
    t = held()
    assert t.on_quote(Quote(T0, None, D(50), D(51)), 0) == [] and t.touched is None and t.stop == 85
    t = touched()
    assert t.on_quote(Quote(T0 + timedelta(minutes=3), D(90), None, D(91)), -1) == []


@pytest.mark.parametrize("path", [(110, 121, 109), (120, 132, 140, 135), (131, 136, 127), (118, 90, 87, 125, 112)])
def test_before_the_stop_is_touched_it_is_start_i(path):
    a, b = held(), held(None)
    for n, px in enumerate(path):
        x, y = see(a, px, minutes=n), see(b, px, minutes=n)
        assert [(i.kind, i.price, i.reason) for i in x] == [(i.kind, i.price, i.reason) for i in y] and a.state == b.state


def test_the_lock_sells_as_a_lock_and_not_with_a_second_chance():
    t = held()
    assert see(t, 121)[0].kind == MOVE_STOP and see(t, 110)[0].reason == "guardian" and t.touched is None


def test_only_these_names_exist():
    assert list(sx.NAMES) == [sx.MAIN, sx.SHADOW, sx.NON_EXPIRY, sx.NON_EXPIRY_30, sx.NON_EXPIRY_BOTH]
    for make in (lambda: sx.trade_class("four_moves"), lambda: sx.trader_class("joined", tr.Trader)):
        with pytest.raises(ValueError):
            make()


# ============================================================================= the lots inside the day's limit
def test_the_rules_of_second():
    r = sx.rules_for(RULES)
    assert r.hard_day_loss and not RULES.hard_day_loss and r.always_two("SENSEX") and r.most_lots("SENSEX") == 2
    assert r.always_two("NIFTY") == RULES.always_two("NIFTY") and r.for_day(T0.date()).always_two("SENSEX")
    own = {"hard_day_loss", "sensex_lots"}
    assert {k: v for k, v in vars(r).items() if k not in own} == {k: v for k, v in vars(RULES).items() if k not in own}
    live = sx.rules_for(TradeRules.from_env({"TE_STRATEGY": START_II, "TE_SENSEX_PAPER": "off"}.get))       # whatever the real trader does
    assert (live.sensex_second, live.sensex_lots, live.sensex_real_from) == (False, 2, None) and not live.takes("SENSEX") == live.paper_side
    assert live.for_day(teacher_trade.SENSEX_REAL_FROM).paper_only == ("SENSEX",)
    live = sx.rules_for(TradeRules.from_env({"TE_STRATEGY": START_II}.get))
    assert live.sensex_real_from is None and live.for_day(teacher_trade.SENSEX_REAL_FROM).paper_only == ("SENSEX",)


def limited(counted, open_trades=(), name=sx.MAIN):
    """The trader of a replay with this much booked today; open_trades: (bought trade, quantity)."""
    x = object.__new__(sx.trader_class(name, tr.Trader))
    x.rules, x.day, x.book = sx.rules_for(RULES), T0.date(), SimpleNamespace(counted_net=D(counted))
    x.live = {n: SimpleNamespace(trade=t, day=x.day, held=q, buy_value=100 * D(q), sell_value=D(0), buy_orders=1,
                                 sell_orders=0, contract=SimpleNamespace(exchange="BFO")) for n, (t, q) in enumerate(open_trades)}
    return x


def lots(x, entry=250, sl=200, t1=300, most=2):
    live = SimpleNamespace(contract=SimpleNamespace(underlying="SENSEX", lot_size=20, exchange="BFO"),
                           levels=CallLevels(D(entry), D(entry), (D(t1),), D(sl)), trade=SimpleNamespace(second=None, expiry_steps=None))
    return x._lots_in_day_limit(live, None, 20 * most, D(entry))


def test_two_lots_only_when_the_limit_holds_at_the_emergency_stop():
    assert lots(limited(0)) == 2                                      # 2 lots x 20 x 100 points = 4,000 and costs
    assert lots(limited(-700)) == 2 and lots(limited(-1000)) == 1     # Start_I's own stop would still allow 2
    assert lots(limited(-4900)) == 0
    assert lots(limited(-1000, name=sx.SHADOW)) == 2                  # it does sell there


def test_main_buys_three_when_the_limit_holds_there_too():
    live = SimpleNamespace(contract=SimpleNamespace(underlying="SENSEX"))
    assert limited(0)._even_lots(live, None, D(100)) == (3, "") and limited(0, name=sx.SHADOW)._even_lots(live, None, D(100)) == (2, "")
    live.contract.underlying = "NIFTY"
    assert limited(0)._even_lots(live, None, D(100))[0] == 2
    near = dict(entry=100, sl=62, t1=120, most=3)                     # 3 lots x 20 x 76 points = 4,560 and costs
    assert [lots(limited(n), **near) for n in (0, -500, -2000)] == [3, 2, 1]
    assert lots(limited(0), most=3) == 2                              # 3 lots x 20 x 100 points would be 6,000


def test_an_open_trade_counts_at_its_emergency_stop_until_it_is_there_or_locked():
    t = held()
    x = limited(0, [(t, 40)])
    first = tr.Trader._worst_day(x)
    assert first - x._worst_day() == pytest.approx(D(600), abs=2) and x._worst_day(but=x.live[0]) == 0
    see(t, 85)
    assert x._worst_day() == tr.Trader._worst_day(x) < first          # the stop itself stands there now
    up = held()
    see(up, 121)
    x = limited(0, [(up, 40)])
    assert up.stop > 100 and x._worst_day() == tr.Trader._worst_day(x) == 0


# ============================================================================= the evening check
@pytest.fixture
def day(tmp_path, quiet, paper, monkeypatch):  # noqa: F811
    """Down to 71, below the first stop at 80 and above the emergency stop at 63 or 62, then back above the buy and its costs."""
    real = dc.records
    monkeypatch.setattr(dc, "records", lambda *a: [*(x for x in real(*a) if x[1] != STOKEN or x[0] < at("10:00:28").timestamp() * 1e9), *(
        (int((at("10:00:50") + timedelta(seconds=5 * n)).timestamp()) * 10**9, STOKEN, packet(STOKEN, px))
        for n, px in enumerate((75, 90, 98, 101)))])
    return dc.load_day(T0.date(), *ledgers(tmp_path, posts=POSTS), CH), archive(tmp_path / "ticks")


@pytest.mark.parametrize("strategy", [SENSEX_GUARDIAN, START_II])
def test_main_and_shadow_are_replayed_and_told(day, strategy):
    d, folder = day
    d.strategy = strategy                                             # whatever NIFTY is traded with
    res = dc.check_day(d, folder)
    assert teacher_trade.TeacherTrade is TeacherTrade and d.strategy == strategy
    main, shadow = res["paper"], res["shadow"]
    (a,), (b,) = main["trades"], shadow["trades"]
    assert (main["rule"], shadow["rule"]) == (sx.MAIN, sx.SHADOW) and main["trouble"] == shadow["trouble"] == []
    assert (a["buy"], a["bought_at"], a["lots"]) == (b["buy"], b["bought_at"], b["lots"] + 1) and a["lots"] == 3
    assert (a["why"], b["why"]) == ("second_back", "stop") and D(main["net"]) > 0 > D(shadow["net"])
    assert json.loads((dc.OUT / f"{T0.date()}.json").read_text(encoding="utf-8")) == res
    m = lambda v: tr.money(D(v))
    text = dc.message(res, [])
    assert f"🧪 Start_I_Sensex_Expiry on paper (no real money): 1 trade, 1 won, {m(main['net'])}." in text
    assert f"SENSEX shadow (Start_I) on paper (no real money): 1 trade, 0 won, {m(shadow['net'])}." in text
    assert "Since" not in text and text.count("• SENSEX 79000 PE") == 4          # (and the three Start_I_Sensex_NonExpiry runs')
    old = {k: v for k, v in res.items() if k != "shadow"}             # a day of the check before these two
    earlier = [{**res, "day": "2026-12-17", "rows": []},
               {**old, "day": "2026-12-16", "rows": [], "paper": {k: v for k, v in main.items() if k != "rule"}},
               {**res, "day": "2026-12-15", "rows": [], "shadow": {"failed": "X", "rule": sx.SHADOW}},
               {**res, "day": "2026-12-14", "rows": [], "paper": {**main, "rule": "an older one"}}]
    text = dc.message(res, earlier)
    for r, won, days in ((main, 2, ", expiry days by the rules of other days"), (shadow, 0, "")):
        assert f"Since 17 Dec{days}: 2 trades, {won} won, {m(2 * D(r['net']))}, worst day {m(r['net'])}." in text
    assert "SENSEX on paper (no real money)" in dc.message({**old, "paper": earlier[1]["paper"]}, [])


def test_the_sensex_rules_are_start_is_whatever_nifty_is_traded_with(day, monkeypatch):
    d, folder = day
    d.strategy, seen, real = START_II, [], dc.replay

    async def look(x, *a, **k):
        seen.append((x.strategy, k.get("paper_side", False), k.get("sensex")))
        return await real(x, *a, **k)
    monkeypatch.setattr(dc, "replay", look)
    dc.check_day(d, folder)
    assert [s for s in seen if s[1]] == [(SENSEX_GUARDIAN, True, name) for name in sx.NAMES]
    assert all(s[2] is None for s in seen if not s[1])


@pytest.mark.parametrize("bad,good", [("paper", "shadow"), ("shadow", "paper")])
def test_a_failure_costs_only_its_own_run(day, monkeypatch, capsys, bad, good):
    d, folder = day
    real, name = dc.replay, {"paper": sx.MAIN, "shadow": sx.SHADOW}[bad]

    async def broken(*a, sensex=None, **k):
        if sensex == name:
            raise RuntimeError("x")
        return await real(*a, sensex=sensex, **k)
    monkeypatch.setattr(dc, "replay", broken)
    res = dc.check_day(d, folder)
    assert res[bad] == {"failed": "RuntimeError", "rule": name} and res[good]["trades"] and res["rows"]
    assert f"{sx.NAMES[name]} failed: RuntimeError" in capsys.readouterr().out
    text = dc.message(res, [{**res, "day": "2026-12-17", "rows": [], bad: {**res[good], "rule": name}}])
    told = "Start_I_Sensex_Expiry" if bad == "paper" else sx.NAMES[name]
    assert f"🧪 {told} on paper: today's result could not be made (RuntimeError)." in text
    assert text.count("Since") == (3 if bad == "paper" else 4)        # (NIFTY's own line, those of NonExpiry_30 and _Both, NonExpiry's beside MAIN)


def test_the_class_is_put_back_when_a_replay_breaks(day, monkeypatch):
    d, folder = day
    monkeypatch.setattr(dc, "records", lambda *a: (_ for _ in ()).throw(ValueError("x")))
    with pytest.raises(ValueError), tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        asyncio.run(dc.replay(d, folder, Path(tmp), paper_side=True, sensex=sx.MAIN))
    assert teacher_trade.TeacherTrade is TeacherTrade


def test_no_sensex_on_paper_no_runs(day, monkeypatch):
    d, folder = day
    monkeypatch.setattr(teacher_trade, "SENSEX_PAPER_FROM", T0.date() + timedelta(days=1))
    res = dc.check_day(d, folder)
    assert "paper" not in res and "shadow" not in res


def test_the_live_trader_does_not_know_them():
    root = Path(tr.__file__).parent
    assert [p.name for p in root.glob("*.py") if "teacher_sensex_rules" in p.read_text(encoding="utf-8")] == ["teacher_daycheck.py"]
