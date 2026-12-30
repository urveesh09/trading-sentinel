"""Start_I_Sensex_NonExpiry (30 Dec 2026), on paper in the evening check on days that are not a SENSEX expiry: no buy right
after a call for the other side, and ten minutes above the buy in place of the profit lock. At any price: until 30 Dec it left
out options over 250, as Start_I_Sensex_NonExpiry_30 and _Both still do."""
import json
from datetime import timedelta
from decimal import Decimal as D

import pytest

import teacher_daycheck as dc
import teacher_sensex_rules as sx
import teacher_trade
import teacher_trader as tr
from teacher_trade import MOVE_STOP, OPEN, SENSEX_GUARDIAN, START_II, Quote, TeacherTrade
from tests.test_teacher_daycheck import at, ledgers, packet, quiet  # noqa: F401 (quiet: a fixture)
from tests.test_teacher_sensex_paper import POSTS, SENSEX, STOKEN, archive, paper  # noqa: F401 (paper: a fixture)
from tests.test_teacher_sensex_rules import held, see
from tests.test_teacher_trader import CALL, CH, T0

NEW = sx.NON_EXPIRY


def mine(**kw):
    return held(NEW, **kw)


# ============================================================================= ten minutes in place of the lock
def test_until_the_lock_would_start_it_is_the_second_chance():
    for path in ((85.05, 85, 71, 102), (85, 70), (88, 85, 90), (110, 119.95, 100, 85, 103), (70,)):
        a, b = mine(), held(sx.MAIN)
        for n, px in enumerate(path):
            x, y = see(a, px, minutes=n), see(b, px, minutes=n)
            assert [(i.kind, i.price, i.reason) for i in x] == [(i.kind, i.price, i.reason) for i in y]
            assert (a.state, a.stop, a.stop_reason, a.touched) == (b.state, b.stop, b.stop_reason, b.touched)
        assert a.held_since is None
    assert see(mine(), 88, oi=-1)[0].reason == "oi_exit" and see(mine(), 88.05, oi=-1) == []


@pytest.mark.parametrize("t1,start", [(140, 120), (110, 108), (125, 120), (120, 116)])
def test_the_ten_minutes_begin_where_the_lock_would(t1, start):
    """At 80% of the way to T1, at most 20 points."""
    t = mine(t1=t1)
    assert see(t, start - .05) == [] and t.held_since is None and t.stop == 85
    move, = see(t, start, minutes=2)
    assert (move.kind, move.price, move.reason) == (MOVE_STOP, 102, "hold_floor") and t.held_since == T0 + timedelta(minutes=2)
    assert (t.stop, t.stop_reason, t.state) == (102, "hold_floor", OPEN)


def test_the_floor_is_the_buy_and_its_costs():
    t = mine(cost=4)
    see(t, 120)
    assert t.stop == D("104.05") and see(t, 104.10, minutes=2) == [] and see(t, 104.05, minutes=3)[0].reason == "hold_floor"


def test_nothing_else_sells_for_ten_minutes_however_far_it_rises_or_falls_back():
    t = mine()
    see(t, 120, minutes=1)
    for n, px in enumerate((150, 190, 121, 103, 102.05, 140)):
        assert see(t, px, minutes=2 + n) == [] and t.stop == 102
    assert see(t, 139, minutes=10.99) == [] and see(t, 139, minutes=11)[0].reason == "hold_over"


def test_the_time_runs_from_the_first_moment_and_a_missing_price_waits():
    t = mine()
    see(t, 120, minutes=1)
    see(t, 160, minutes=9)
    assert t.on_quote(Quote(T0 + timedelta(minutes=12), D(130), None, D(131)), 0) == [] and t.state == OPEN
    assert t.on_quote(Quote(T0 + timedelta(minutes=12), None, D(130), D(131)), 0) == [] and t.state == OPEN
    assert see(t, 130, minutes=12)[0].reason == "hold_over"


def test_the_square_off_comes_first():
    t = mine()
    see(t, 120, minutes=1)
    assert t.on_quote(Quote(T0.replace(hour=15, minute=15), D(130), D(130), D(130)), 0)[0].reason == "square_off"


def test_a_last_price_already_at_the_floor_sells_at_once():
    assert see(mine(), 101, bid=120)[0].reason == "crossed_on_raise"


def test_no_floor_that_would_not_earn():
    t = mine(t1=103, cost=4)                                          # 80% of the way is still below the costs
    assert see(t, 102.4) == [] and see(t, 104.05) == [] and t.held_since is None
    assert see(t, 104.1)[0].price == D("104.05")


def test_a_floor_below_the_stop_changes_nothing_but_the_time_runs():
    t = mine()
    t.stop, t.stop_reason = D(105), "break_even"
    assert see(t, 120, minutes=1) == [] and (t.stop, t.stop_reason) == (105, "break_even") and t.held_since
    assert see(t, 118, minutes=11)[0].reason == "hold_over"


def test_the_day_limits_stop_gives_way_to_the_floor():
    t = mine(least=D(90))
    assert t.stop == 90 and see(t, 120)[0].price == 102


def test_nifty_is_left_alone():
    a, b = mine(underlying="NIFTY"), held(None, underlying="NIFTY")
    assert (a.lock_at, a.guard_arm) == (b.lock_at, b.guard_arm)
    for n, px in enumerate((110, 133, 150, 141, 120)):
        assert [(i.kind, i.price, i.reason) for i in see(a, px, minutes=n)] == [(i.kind, i.price, i.reason) for i in see(b, px, minutes=n)]


# ============================================================================= which calls it leaves out
def call(mid, side="CE", high="100"):
    return {"origin_message_id": mid, "option_type": side, "entry_high": high}


def said(*texts):
    return [{"message_id": n + 1, "what": x} for n, x in enumerate(texts)]


@pytest.mark.parametrize("high,out", [("250", None), ("250.05", sx.TOO_DEAR), ("310", sx.TOO_DEAR), ("30", None), (None, None)])
def test_the_top_of_the_range_over_250(high, out):
    """Only the two longer runs ask it."""
    assert [sx.left_out(n, call(9, high=high), []) for n in (sx.NON_EXPIRY_30, sx.NON_EXPIRY_BOTH, NEW)] == [out, out, None]


def test_a_dear_call_for_the_other_side_is_still_left_out():
    calls = said("SENSEX 79000 PE @300")                               # (and a dear call counts as his last one)
    assert sx.left_out(NEW, call(9, high="310"), calls) == sx.left_out(NEW, call(9), calls) == sx.TURNED
    assert sx.left_out(sx.NON_EXPIRY_30, call(9, high="310"), calls) == sx.TOO_DEAR


@pytest.mark.parametrize("before,out", [
    ((), None), (("SENSEX 79000 CE @95",), None), (("SENSEX 79000 PE @95",), sx.TURNED),
    (("SENSEX 79000 PE @95", "SENSEX 79100 CE @90-95"), None), (("SENSEX 79000 CE @95", "SENSEX 79100 PE"), sx.TURNED),
    (("SENSEX 79000 CE @95", "NIFTY 26000 PE @95", "unreadable call"), None),       # only SENSEX, and only what names a side
    (("SENSEX PE @95",), sx.TURNED), (("SENSEX 79000 @95",), None)])
def test_right_after_a_call_for_the_other_side(before, out):
    assert {sx.left_out(n, call(9), said(*before)) for n in (NEW, sx.NON_EXPIRY_30, sx.NON_EXPIRY_BOTH)} == {out}


def test_its_own_post_and_later_ones_do_not_count():
    calls = said("SENSEX 79000 CE @95", "SENSEX 79100 CE @95", "SENSEX 79200 PE @95")
    assert sx.left_out(NEW, call(2), calls) is None and sx.left_out(NEW, call(4), calls) == sx.TURNED


# ============================================================================= the evening check
def made(tmp_path, posts, strategy=START_II, expiry=None, name="ticks"):
    d = dc.load_day(T0.date(), *ledgers(tmp_path, posts=posts), CH)
    d.strategy, folder = strategy, archive(tmp_path / name)
    if expiry:
        path = folder / "instruments.jsonl"
        path.write_text("\n".join(json.dumps({**r, "expiry": expiry} if r["underlying"] == "SENSEX" else r)
                                  for r in map(json.loads, path.read_text().splitlines())))
    return d, folder


@pytest.mark.parametrize("strategy", [SENSEX_GUARDIAN, START_II])
def test_it_is_replayed_and_told_beside_the_others(tmp_path, quiet, paper, strategy):  # noqa: F811
    res = dc.check_day(*made(tmp_path, POSTS, strategy))
    p = res["non_expiry"]
    (a,), (b,) = p["trades"], res["paper"]["trades"]
    assert p["rule"] == NEW and p["any_price"] is True and p["trouble"] == [] and {**a, "why": 0} == {**b, "why": 0} and a["lots"] == 3
    assert teacher_trade.TeacherTrade is TeacherTrade
    assert json.loads((dc.OUT / f"{T0.date()}.json").read_text(encoding="utf-8")) == res
    text, net = dc.message(res, []), tr.money(D(p["net"]))
    assert f"🧪 Start_I_Sensex_NonExpiry on paper (no real money): 1 trade, 0 won, {net}." in text
    assert "left out" not in text and text.count("• SENSEX 79000 PE") == 4


def test_a_rise_is_held_for_ten_minutes(tmp_path, quiet, paper, monkeypatch):  # noqa: F811
    real = dc.records
    rise = [(int(at(t).timestamp()) * 10**9, STOKEN, packet(STOKEN, px)) for t, px in
            (("10:00:30", 109), ("10:03:00", 104), ("10:06:00", 128), ("10:10:29", 131), ("10:10:31", 133), ("10:20:00", 90))]
    monkeypatch.setattr(dc, "records", lambda *a: sorted(
        [*(x for x in real(*a) if x[1] != STOKEN or x[0] < at("10:00:20").timestamp() * 1e9), *rise], key=lambda x: x[0]))
    res = dc.check_day(*made(tmp_path, POSTS))
    (a,), (b,) = res["non_expiry"]["trades"], res["paper"]["trades"]
    assert (a["why"], D(a["sell"])) == ("hold_over", 133) and a["sold_at"].startswith(f"{T0.date()}T10:10:31")
    assert D(b["sell"]) < 110 and D(a["net"]) > D(b["net"])


def test_the_calls_it_leaves_out_are_told_and_the_others_still_trade_them(tmp_path, quiet, paper):  # noqa: F811
    other = SENSEX.replace("PE", "CE").replace("79000", "79300")
    dear = SENSEX.replace("@95", "@300").replace("110/130", "330/350").replace("SL 80", "SL 260").replace("79000", "78000")
    res = dc.check_day(*made(tmp_path, ((1, "new", CALL, None), (2, "new", other, None), (3, "new", SENSEX, None), (4, "new", dear, None))))
    p, longer = res["non_expiry"], res["non_expiry_30"]
    assert not p["trades"] and p["not_bought"][f"{CH}:3"] == sx.TURNED and sx.TOO_DEAR not in str(p)
    assert [longer["not_bought"][f"{CH}:{n}"] for n in (3, 4)] == [sx.TURNED, sx.TOO_DEAR]
    assert [x["what"] for x in res["paper"]["trades"]] and sx.TURNED not in str(res["paper"]) and sx.TOO_DEAR not in str(res["shadow"])
    said_ = dc.message(res, []).splitlines()
    first = said_.index("🧪 Start_I_Sensex_NonExpiry on paper (no real money): no trades today.")
    assert said_[first + 1] == "Calls it left out: 1 right after a call for the other side."
    assert said_[first + 2:first + 4] == ["🧪 Start_I_Sensex_NonExpiry_30 on paper (no real money): no trades today.",
                                          "Calls it left out: 1 over 250, 1 right after a call for the other side."]


def test_a_call_over_250_is_bought_and_only_the_longer_runs_leave_it_out(tmp_path, quiet, paper, monkeypatch):  # noqa: F811
    real = dc.records
    dear = [(int(at(t).timestamp()) * 10**9, STOKEN, packet(STOKEN, px)) for t, px in
            (("09:59:00", 300), ("10:00:04", 300), ("10:00:30", 322), ("10:05:00", 340), ("10:10:31", 336), ("10:20:00", 250))]
    monkeypatch.setattr(dc, "records", lambda *a: sorted([*(x for x in real(*a) if x[1] != STOKEN), *dear], key=lambda x: x[0]))
    post = SENSEX.replace("@95", "@300").replace("110/130", "330/350").replace("SL 80", "SL 260")
    res = dc.check_day(*made(tmp_path, ((1, "new", CALL, None), (2, "new", post, None))))
    a, = res["non_expiry"]["trades"]
    assert (D(a["buy"]), D(a["sell"]), a["why"]) == (300, 336, "hold_over") and not res["non_expiry"]["trouble"]
    longer, both = res["non_expiry_30"], res["non_expiry_both"]
    assert not longer["trades"] and longer["not_bought"][f"{CH}:2"] == sx.TOO_DEAR
    assert not both["trades"] and both["not_bought"][f"{CH}:2"] == "did_not_come_back_5"       # (class 2: it waits for its proof)
    assert all("any_price" not in res[k] for k in ("paper", "shadow", "non_expiry_30", "non_expiry_both"))


def test_the_days_with_the_limit_of_250_are_not_counted(tmp_path, quiet, paper):  # noqa: F811
    res = dc.check_day(*made(tmp_path, POSTS))
    old = {**{k: v for k, v in res["non_expiry"].items() if k != "any_price"}, "trades": [], "net": "0"}
    before = {**res, "day": "2026-12-16", "rows": [], "non_expiry": old}
    after = {**res, "day": "2026-12-17", "rows": []}
    since = lambda earlier: [x[:22] for x in dc.message(res, earlier).splitlines() if "without its best day" in x]
    assert since([before]) == ["Since 16 Dec (2 days):"]                    # Start_I_Sensex_NonExpiry_Both's only
    assert since([after, before]) == ["Since 17 Dec (2 days):", "Since 17 Dec (2 days):", "Since 16 Dec (3 days):"]


def test_a_nifty_call_is_not_one_it_left_out(tmp_path, quiet, paper):  # noqa: F811
    levels = "BUY NIFTY 25800 CE 22 DEC @300 TARGET 330/350 SL 260"
    res = dc.check_day(*made(tmp_path, ((1, "new", CALL, None), (2, "new", SENSEX, None), (3, "new", levels, None))))
    assert res["non_expiry"]["not_bought"][f"{CH}:3"] == "not part of the paper run" and "left out" not in dc.message(res, [])


def test_not_on_a_sensex_expiry_day(tmp_path, quiet, paper):  # noqa: F811
    today = SENSEX.replace("24 DEC", "21 DEC")
    d, folder = made(tmp_path, ((1, "new", CALL, None), (2, "new", today, None)), expiry=T0.date().isoformat())
    assert dc.sensex_expires(folder, d.day) and not dc.sensex_expires(folder, d.day + timedelta(days=1))
    res = dc.check_day(d, folder)
    assert "non_expiry" not in res and res["paper"]["trades"] and "NonExpiry" not in dc.message(res, [])
    assert not dc.sensex_expires(archive(tmp_path / "usual"), d.day)       # (NIFTY's expiry is not asked)


def test_since_it_began_beside_the_live_rules(tmp_path, quiet, paper):  # noqa: F811
    res = dc.check_day(*made(tmp_path, POSTS))
    p, m = res["non_expiry"], lambda v: tr.money(D(v))
    good = {**p, "net": "900", "trades": [{**p["trades"][0], "net": "900"}]}
    day = lambda n, **kw: {**res, "day": f"2026-12-{n}", "rows": [], **kw}
    earlier = [day(17, non_expiry=good), day(16, non_expiry={"failed": "X", "rule": NEW}), day(15, paper={**res["paper"], "rule": "an older one"}),
               {k: v for k, v in day(14).items() if k != "non_expiry"}]
    text = dc.message(res, earlier)
    assert (f"Since 17 Dec (2 days): 2 trades, 1 won, {m(900 + D(p['net']))}, without its best day {m(p['net'])}. "
            f"Start_I_Sensex_Expiry's rules on the same days: {m(2 * D(res['paper']['net']))}.") in text
    line = [x for x in dc.message(res, earlier[1:]).splitlines() if "without its best day" in x]
    assert len(line) == 2 and "Start_I_Sensex_NonExpiry's rules" in line[0]        # (Start_I_Sensex_NonExpiry_30's own, then _Both's)


def test_a_failure_costs_only_its_own_run(tmp_path, quiet, paper, monkeypatch, capsys):  # noqa: F811
    real = dc.replay

    async def broken(*a, sensex=None, **k):
        if sensex == NEW:
            raise RuntimeError("x")
        return await real(*a, sensex=sensex, **k)
    monkeypatch.setattr(dc, "replay", broken)
    res = dc.check_day(*made(tmp_path, POSTS))
    assert res["non_expiry"] == {"failed": "RuntimeError", "rule": NEW} and res["paper"]["trades"] and res["shadow"]["trades"] and res["rows"]
    assert "Start_I_Sensex_NonExpiry failed: RuntimeError" in capsys.readouterr().out
    assert "🧪 Start_I_Sensex_NonExpiry on paper: today's result could not be made (RuntimeError)." in dc.message(res, [])


def test_errors_of_the_run_are_told(tmp_path, quiet, paper):  # noqa: F811
    res = dc.check_day(*made(tmp_path, POSTS))
    res["non_expiry"]["trouble"] = ["x", "y"]
    assert "This paper run had 2 errors" in dc.message(res, [])


def test_the_others_are_as_they_were():
    assert list(sx.NAMES) == [sx.MAIN, sx.SHADOW, NEW, sx.NON_EXPIRY_30, sx.NON_EXPIRY_BOTH] and sx.NAMES[NEW] == "Start_I_Sensex_NonExpiry"
    assert sx.trader_class(NEW, tr.Trader).__mro__[1].__name__ == sx.trader_class(sx.MAIN, tr.Trader).__name__ == "SecondTrader"
    assert "new_call" not in vars(sx.trader_class(sx.MAIN, tr.Trader)) and (sx.HOLD[NEW], sx.KEEP[NEW]) == (timedelta(minutes=10), 0)
    assert sx.TOP == {NEW: None, sx.NON_EXPIRY_30: 250, sx.NON_EXPIRY_BOTH: 250}
    a, b = held(sx.MAIN), held(None)
    assert (a.lock_at, a.guard_arm) == (b.lock_at, b.guard_arm)
