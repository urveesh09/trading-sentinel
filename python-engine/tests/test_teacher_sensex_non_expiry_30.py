"""Start_I_Sensex_NonExpiry_30 (30 Dec 2026), on paper in the evening check: the calls of Start_I_Sensex_NonExpiry up to 250, held thirty
minutes above the buy with a stop that keeps a quarter of the best gain."""
from datetime import timedelta
from decimal import Decimal as D

import pytest

import teacher_daycheck as dc
import teacher_sensex_rules as sx
import teacher_trader as tr
from teacher_trade import MOVE_STOP, OPEN
from tests.test_teacher_daycheck import at, packet, quiet  # noqa: F401 (quiet: a fixture)
from tests.test_teacher_sensex_non_expiry import made
from tests.test_teacher_sensex_paper import POSTS, SENSEX, STOKEN, paper  # noqa: F401 (paper: a fixture)
from tests.test_teacher_sensex_rules import held, see
from tests.test_teacher_trader import CALL, CH

TEN, NEW = sx.NON_EXPIRY, sx.NON_EXPIRY_30


def mine(**kw):
    return held(NEW, **kw)


def test_its_numbers():
    assert sx.NAMES[NEW] == "Start_I_Sensex_NonExpiry_30" and (sx.HOLD[NEW], sx.KEEP[NEW]) == (timedelta(minutes=30), D("0.25"))


@pytest.mark.parametrize("path", [(85.05, 85, 71, 102), (85, 70), (88, 85, 90), (110, 119.95, 100, 85, 103), (70,)])
def test_until_the_hold_it_is_the_ten_minute_run(path):
    a, b = mine(), held(TEN)
    for n, px in enumerate(path):
        x, y = see(a, px, minutes=n), see(b, px, minutes=n)
        assert [(i.kind, i.price, i.reason) for i in x] == [(i.kind, i.price, i.reason) for i in y]
        assert (a.state, a.stop, a.stop_reason, a.touched, a.held_since) == (b.state, b.stop, b.stop_reason, b.touched, None)


def test_the_stop_keeps_a_quarter_of_the_best_gain_and_never_falls():
    t = mine()
    move, = see(t, 120, minutes=1)                                    # bought at 100: a quarter of 20
    assert (move.kind, move.price, move.reason) == (MOVE_STOP, 105, "hold_floor") and t.state == OPEN
    assert see(t, 110, minutes=2) == [] and t.stop == 105
    assert see(t, 180, minutes=3)[0].price == 120 and see(t, 150, minutes=4) == [] and t.stop == 120
    assert see(t, 120.05, minutes=5) == [] and see(t, 120, minutes=6)[0].reason == "hold_floor"


def test_never_below_the_buy_and_its_costs():
    t = mine(cost=8)
    see(t, 120, minutes=1)
    assert t.stop == D("108.05")
    assert see(t, 131, minutes=2) == [] and t.stop == D("108.05")
    assert see(t, 140, minutes=3)[0].price == 110


def test_a_quarter_between_two_ticks_is_rounded_up():
    assert see(mine(), 120.1)[0].price == D("105.05")                 # a quarter of 20.10 is 5.025


def test_it_is_sold_after_thirty_minutes():
    t = mine()
    see(t, 120, minutes=1)
    assert see(t, 119, minutes=11) == [] and see(t, 119, minutes=30.99) == []
    assert see(t, 119, minutes=31)[0].reason == "hold_over"


def test_a_last_price_already_at_the_raised_stop_sells_at_once():
    t = mine()
    see(t, 120, minutes=1)
    assert see(t, 118, bid=180, minutes=2)[0].reason == "crossed_on_raise"


def test_the_ten_minute_run_keeps_its_own_stop():
    t = held(TEN)
    see(t, 120, minutes=1)
    assert see(t, 180, minutes=3) == [] and t.stop == 102 and see(t, 180, minutes=11)[0].reason == "hold_over"


def test_nifty_is_left_alone():
    a, b = mine(underlying="NIFTY"), held(None, underlying="NIFTY")
    for n, px in enumerate((110, 133, 150, 141, 120)):
        assert [(i.kind, i.price, i.reason) for i in see(a, px, minutes=n)] == [(i.kind, i.price, i.reason) for i in see(b, px, minutes=n)]


def test_a_far_run_is_held_and_told_beside_the_ten_minute_run(tmp_path, quiet, paper, monkeypatch):  # noqa: F811
    real = dc.records
    rise = [(int(at(t).timestamp()) * 10**9, STOKEN, packet(STOKEN, px)) for t, px in
            (("10:00:30", 109), ("10:03:00", 104), ("10:06:00", 128), ("10:10:31", 133), ("10:20:00", 180), ("10:30:31", 175), ("10:40:00", 90))]
    monkeypatch.setattr(dc, "records", lambda *a: sorted(
        [*(x for x in real(*a) if x[1] != STOKEN or x[0] < at("10:00:20").timestamp() * 1e9), *rise], key=lambda x: x[0]))
    res = dc.check_day(*made(tmp_path, POSTS))
    (a,), (b,) = res["non_expiry_30"]["trades"], res["non_expiry"]["trades"]
    assert res["non_expiry_30"]["rule"] == NEW and res["non_expiry_30"]["trouble"] == []
    assert (a["why"], D(a["sell"])) == ("hold_over", 175) and (b["why"], D(b["sell"])) == ("hold_over", 133) and a["buy"] == b["buy"]
    text = dc.message(res, [{**res, "day": "2026-12-17", "rows": []}])
    m = lambda k: tr.money(2 * D(res[k]["net"]))
    assert f"🧪 Start_I_Sensex_NonExpiry_30 on paper (no real money): 1 trade, 1 won, {tr.money(D(a['net']))}." in text
    assert f"{m('non_expiry_30')}, without its best day {tr.money(D(a['net']))}. Start_I_Sensex_NonExpiry's rules on the same days: {m('non_expiry')}." in text
    assert f"Start_I_Sensex_Expiry's rules on the same days: {m('paper')}." in text


def test_it_also_leaves_out_what_is_over_250_and_says_so(tmp_path, quiet, paper):  # noqa: F811
    other = SENSEX.replace("PE", "CE").replace("79000", "79300")
    dear = SENSEX.replace("@95", "@300").replace("110/130", "330/350").replace("SL 80", "SL 260").replace("79000", "78000")
    res = dc.check_day(*made(tmp_path, ((1, "new", CALL, None), (2, "new", other, None), (3, "new", SENSEX, None), (4, "new", dear, None))))
    a, b = res["non_expiry_30"], res["non_expiry"]
    assert not a["trades"] and a["not_bought"][f"{CH}:3"] == b["not_bought"][f"{CH}:3"] == sx.TURNED
    assert a["not_bought"][f"{CH}:4"] == sx.TOO_DEAR != b["not_bought"].get(f"{CH}:4")
    assert dc.message(res, []).count("Calls it left out") == 2


def test_not_on_a_sensex_expiry_day(tmp_path, quiet, paper):  # noqa: F811
    d, folder = made(tmp_path, ((1, "new", CALL, None), (2, "new", SENSEX.replace("24 DEC", "21 DEC"), None)), expiry="2026-12-21")
    res = dc.check_day(d, folder)
    assert "non_expiry_30" not in res and "NonExpiry" not in dc.message(res, [])


def test_a_failure_costs_only_its_own_run(tmp_path, quiet, paper, monkeypatch):  # noqa: F811
    real = dc.replay

    async def broken(*a, sensex=None, **k):
        if sensex == NEW:
            raise RuntimeError("x")
        return await real(*a, sensex=sensex, **k)
    monkeypatch.setattr(dc, "replay", broken)
    res = dc.check_day(*made(tmp_path, POSTS))
    assert res["non_expiry_30"] == {"failed": "RuntimeError", "rule": NEW} and res["non_expiry"]["trades"] and res["paper"]["trades"]
    assert "🧪 Start_I_Sensex_NonExpiry_30 on paper: today's result could not be made (RuntimeError)." in dc.message(res, [])
