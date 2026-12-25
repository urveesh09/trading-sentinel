"""The extra lot of Start_I, on paper only (teacher_extra): what it adds, what it leaves out, how it is sold, and that
neither the replay nor the live trader changes because of it. Offline, on small made-up days."""
import asyncio
import dataclasses
import json
from datetime import timedelta
from decimal import Decimal as D
from pathlib import Path

import pytest

import teacher_daycheck as dc
import teacher_extra as tx
from teacher_broker import side_charges
from teacher_trade import Quote
from tests.test_teacher_daycheck import DAY, ID, OFF, STRATEGY, at, ledgers, packet, quiet, write_archive  # noqa: F401
from tests.test_teacher_trader import CH, TOKEN

INDEX = 256265
CALL = "BUY NIFTY 26000 CE 22 DEC @95 TARGET 110/130 SL 80"          # bought at 96: 14 to go, so fast is above 1.45


@pytest.fixture
def trial(monkeypatch):
    """The test world's day belongs to the paper trial."""
    monkeypatch.setattr(dc, "EXTRA_FROM", DAY)


def a_day(after, *, swing=2, ran=40, qty=650, buy_qty=None):
    """The index `ran` points up over ten minutes (not in the last one), the option swinging every second by `swing`,
    96 when the call is bought, then the prices `after`, one every 5 seconds. The archive's ticks."""
    out = [(at("09:49:30"), INDEX, packet(INDEX, 26000)), (at("09:49:58"), INDEX, packet(INDEX, 26000)),
           (at("09:58:00"), INDEX, packet(INDEX, 26000 + ran))]
    for n in range(62):
        out.append((at("09:59:00") + timedelta(seconds=n), TOKEN, packet(TOKEN, 94 + swing * (n % 2), qty=buy_qty or qty)))
    px = lambda p, n: packet(TOKEN, p, D(str(p)) - D("0.1"), p, qty=n)
    out.append((at("10:00:02"), TOKEN, px(96, buy_qty or qty)))
    out += [(at("10:00:07") + timedelta(seconds=5 * n), TOKEN, px(p, qty)) for n, p in enumerate(after)]
    return out


def go(tmp_path, ticks, cash=None, name="d"):
    (tmp_path / name).mkdir()
    reader, trader = ledgers(tmp_path / name, posts=((1, "new", CALL, None),), trade=False)
    d = dc.load_day(DAY, reader, trader, CH)
    if cash is not None:
        d.cash = D(cash)
    return d, write_archive(tmp_path / name / "ticks", ticks)


def followed(tmp_path, ticks, cash=None, name="d"):
    d, folder = go(tmp_path, ticks, cash, name)
    x, one, two = tx.ExtraLots(), tmp_path / name / "with", tmp_path / name / "without"
    one.mkdir()
    two.mkdir()
    with_it = asyncio.run(dc.replay(d, folder, one, setting=OFF, extra=x))
    assert with_it == asyncio.run(dc.replay(d, folder, two, setting=OFF)), "the replay must not change"
    assert x.failed is None and with_it["trouble"] == []
    return with_it["trades"], x.result()["trades"]


# ============================================================================= the pieces
def test_units_after_the_normal_lots():
    levels = ((65, D(100)), (0, D(1)), (100, D(101)), (100, D(103)))
    assert tx.beyond(levels, 0, 65) == 100 and tx.beyond(levels, 65, 65) == 101
    assert tx.beyond(levels, 130, 65) == (35 * D(101) + 30 * D(103)) / 65
    assert tx.beyond(levels, 250, 65) is None and tx.beyond((), 0, 65) is None


def test_the_usual_one_second_move_of_the_last_minute():
    p = tx.Prices()
    p.note(1, at("09:14:59"), D(50))                                # before the open: not a price of today
    p.note(1, at("09:15:05"), D(80))
    assert p.speed(1, at("09:15:10")) == 0
    p.note(1, at("10:00:00"), D(100))
    p.note(1, at("10:00:30"), D(103))
    p.note(1, at("10:00:30") + timedelta(milliseconds=900), D(104))  # the last price of a second counts
    p.note(1, at("10:00:50"), D(101))
    p.note(1, at("10:00:51"), None)
    assert p.speed(1, at("10:01:00")) == pytest.approx(((16 + 9) / 60) ** 0.5)
    assert p.speed(1, at("10:01:30")) == pytest.approx((9 / 60) ** 0.5)       # the first move is over 60 s old
    assert p.speed(1, at("10:02:00")) == 0 and p.speed(2, at("10:01:00")) == 0


def test_how_far_nifty_ran():
    p = tx.Prices()
    p.note(1, at("09:14:00"), D(1))
    p.note(1, at("09:15:00"), D(26000))
    p.note(1, at("09:24:00"), D(26055))
    assert p.run(1, "CE", at("09:25:00")) is None                    # 599 whole seconds: no check yet
    assert p.run(1, "CE", at("09:25:01")) == 55 and p.run(1, "PE", at("09:25:01")) == -55
    p.note(1, at("09:26:10"), D(26100))
    assert p.run(1, "CE", at("09:26:10")) == 55                      # never the second still going on
    assert p.run(1, "CE", at("09:26:11")) == 100
    for n in range(1200):
        p.note(1, at("09:30:00") + timedelta(seconds=n), D(26000 + n))
    assert p.run(1, "CE", at("09:50:00")) == 600 and len(p.seen[1]) < 620 and p.run(9, "CE", at("09:50:00")) is None


# ============================================================================= whole small days
def test_a_fast_option_gets_it_and_it_is_sold_with_the_trade(tmp_path, quiet):  # noqa: F811
    trades, (x,) = followed(tmp_path, a_day([98, 99, 90, 70]))
    t = trades[ID]
    assert t["lots"] == 1 and x["added"] and x["normal_lots"] == 1 and x["speed"] > 1.45 and D(x["run"]) == 40
    assert D(x["buy"]) == 96 and D(x["sell"]) == D(t["sell"]).quantize(D("0.01")) and x["sold_why"] == t["why"]
    value, one = D(x["sell"]) * 65, D(96) * 65                      # it costs what it adds to the same two orders
    extra = (side_charges("NFO", "BUY", 2 * one) - side_charges("NFO", "BUY", one)
             + side_charges("NFO", "SELL", 2 * value) - side_charges("NFO", "SELL", value))
    assert D(x["net"]) == (value - one - extra).quantize(D("0.01")) and extra < 20


def test_it_pays_the_offers_after_the_normal_lot_and_only_inside_the_limit(tmp_path, quiet, monkeypatch):  # noqa: F811
    trades, (x,) = followed(tmp_path, a_day([97, 70], buy_qty=100))  # 100 at 96 and 100 at 96.05
    assert D(trades[ID]["buy"]) == 96 and D(x["buy"]) == ((35 * D(96) + 30 * D("96.05")) / 65).quantize(D("0.01"))
    seen = dc.decode_quote

    def dear(raw, now):                                             # the second level is above the limit of 100
        token, q = seen(raw, now)
        return token, dataclasses.replace(q, asks=(q.asks[0], (650, D("100.05"))))
    monkeypatch.setattr(dc, "decode_quote", dear)
    trades, (x,) = followed(tmp_path, a_day([97, 70], buy_qty=100), name="e")
    assert trades[ID]["lots"] == 1 and x["why"] == "offers"


def test_alone_at_two_over_the_buy_once_it_was_four_over(tmp_path, quiet):  # noqa: F811
    trades, (x,) = followed(tmp_path, a_day([99.9, 98, 97.5, 99, 90, 70], swing=2))
    assert x["sold_why"] != "guard"                                  # the bid was never 4 over the buy
    trades, (x,) = followed(tmp_path, a_day([100.1, 99, 98, 99, 104, 70], swing=2), name="e")
    assert x["sold_why"] == "guard" and D(x["sell"]) == D("97.90") and x["sold_at"] < trades[ID]["sold_at"]
    one, value = D(96) * 65, D("97.90") * 65
    assert D(x["net"]) == (value - one - side_charges("NFO", "BUY", 2 * one) + side_charges("NFO", "BUY", one)
                           - side_charges("NFO", "SELL", value)).quantize(D("0.01"))
    assert trades[ID]["why"] != "guard" and D(trades[ID]["sell"]) < 80


@pytest.mark.parametrize("why,made,cash", [
    ("slow", dict(swing=1), None), ("ran", dict(ran=51), None), ("", dict(ran=50), None),
    ("offers", dict(buy_qty=20), None), ("money", {}, 13000), ("", {}, 13200)])
def test_what_leaves_it_out(tmp_path, quiet, why, made, cash):  # noqa: F811
    trades, (x,) = followed(tmp_path, a_day([97, 70], **made), cash)
    assert trades[ID]["lots"] == 1 and x["why"] == why and x["added"] == (not why)      # the normal lot either way
    assert why == "" or (x["buy"], x["sell"], x["net"]) == (None, None, None)


def test_the_days_profit_is_not_money_for_it(tmp_path, quiet, monkeypatch):  # noqa: F811
    d, folder = go(tmp_path, a_day([98, 70]), 13200)
    real = dc.tr.Trader.ensure_day

    def won(self, day):
        real(self, day)
        self.book.day_net = D(300)                                   # (the wallet of a replay would count it)
    monkeypatch.setattr(dc.tr.Trader, "ensure_day", won)
    x = tx.ExtraLots()
    asyncio.run(dc.replay(d, folder, tmp_path, setting=OFF, extra=x))
    assert x.result()["trades"][0]["why"] == "money"


def test_sold_by_the_clock_and_a_loss_before_is_noted(tmp_path, quiet, monkeypatch):  # noqa: F811
    ticks = a_day([98]) + [(at("15:14:50"), TOKEN, packet(TOKEN, 99, 98.9, 99))]
    d, folder = go(tmp_path, ticks)
    real = dc.tr.Trader.ensure_day

    def lost(self, day):
        real(self, day)
        self.book.last_loss = True
    monkeypatch.setattr(dc.tr.Trader, "ensure_day", lost)
    x = tx.ExtraLots()
    trades = asyncio.run(dc.replay(d, folder, tmp_path, setting=OFF, extra=x))["trades"]
    x, = x.result()["trades"]
    assert trades[ID]["why"] == x["sold_why"] == "square_off" and D(x["sell"]) == D("98.90") and x["after_loss"]
    assert x["sold_at"][11:16] == "15:15"


# ============================================================================= the evening's message
def test_the_message_says_it_and_nothing_else_moves(tmp_path, quiet, trial):  # noqa: F811
    d, folder = go(tmp_path, a_day([98, 104, 109, 110, 100]))
    res = dc.check_day(d, folder)
    x, = res["extra"]["trades"]
    assert json.loads((dc.OUT / f"{DAY}.json").read_text(encoding="utf-8")) == res and D(x["net"]) > 0
    text = dc.message(res, [])
    assert f"🧪 Extra lot on paper (no real money): 1 trade, 1 won, {dc.money(D(x['net']))}." in text
    assert "• NIFTY 26000 CE 22 Dec, on top of 1 lot: ₹" in text and "Extra lot since" not in text
    out = {**x, "added": False, "why": "ran", "run": "61.70", "net": None, "normal_lots": 3}
    quiet_day = {**res, "extra": {"trades": [out, {**out, "why": "slow"}]}}
    text = dc.message(quiet_day, [{**res, "day": "2026-12-20"}, {**res, "day": "2026-12-19", "extra": {"failed": "X: y", "trades": [x]}},
                                  {k: v for k, v in res.items() if k != "extra"} | {"day": "2026-12-18"}])
    assert "🧪 Extra lot on paper: not used today (2 NIFTY trades)." in text
    assert "on top of 3 lots: left out, NIFTY had already run 62 points." in text and text.count("left out") == 1
    assert f"Extra lot since 20 Dec: 1 trade, 1 won, {dc.money(D(x['net']))}" in text


def test_not_before_its_first_day_nor_with_another_strategy(tmp_path, quiet, monkeypatch):  # noqa: F811
    assert dc.EXTRA_FROM.isoformat() == "2026-12-28" and STRATEGY == dc.SENSEX_GUARDIAN
    d, folder = go(tmp_path, a_day([98, 70]))
    res = dc.check_day(d, folder)
    assert "extra" not in res and "Extra lot" not in dc.message(res, [])
    monkeypatch.setattr(dc, "EXTRA_FROM", DAY)
    d.strategy = "pinnacle_g_stretch3"
    assert "extra" not in dc.check_day(d, folder)


def test_an_error_in_it_never_costs_the_day_its_comparison(tmp_path, quiet, trial, monkeypatch):  # noqa: F811
    fails = iter([True])                                             # once; nothing of that day may be used after it
    monkeypatch.setattr(tx.Prices, "speed", lambda *a: 1 / 0 if next(fails, False) else 5.0)
    d, folder = go(tmp_path, a_day([98, 70]))
    res = dc.check_day(d, folder)
    assert res["rows"][0]["replay"]["net"] and res["trouble"] == [] and res["extra"]["failed"].startswith("ZeroDivisionError")
    assert res["extra"]["trades"] == []
    assert "Extra lot on paper: today's result could not be made (ZeroDivisionError)." in dc.message(res, [])


def test_the_live_trader_does_not_know_it():
    here = Path(tx.__file__).parent
    users = [p.name for p in here.glob("teacher_*.py") if "teacher_extra" in p.read_text(encoding="utf-8") and p.name != "teacher_extra.py"]
    assert users == ["teacher_daycheck.py"]
    assert Quote(at("10:00:00"), D(1)).asks == ()                    # a price without depth: no units on offer, no extra lot
