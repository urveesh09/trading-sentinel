"""Start_III (start_iii, 28 Dec 2026): Start_II with one or three NIFTY lots, and the strategy on paper beside the real
one in the evening check (Start_III beside Start_II, and the other way round)."""
import dataclasses
import json
from decimal import Decimal as D

import pytest

import teacher_daycheck as dc
import teacher_trader as tr
from teacher_broker import side_charges
from teacher_trade import (CLOSED, OPEN, SENSEX_GUARDIAN, SENSEX_PAPER_FROM, START_II, START_III, STRATEGIES, CallLevels,
                           Quote, TeacherTrade, TradeRules)
from tests.test_teacher_close_cash_lots import called
from tests.test_teacher_day_terms import MODES
from tests.test_teacher_daycheck import CH, DAY, at, ledgers, quiet  # noqa: F401
from tests.test_teacher_extra import a_day, go
from tests.test_teacher_trader import CALL2, EXP, T0, TOKEN2, FakeKite, World, _kb, depth_tick, run

env = lambda name, **kw: TradeRules.from_env({"TE_STRATEGY": name, **kw}.get)
TWO, THREE = env(START_II), env(START_III)


# ============================================================================= the settings
def test_it_is_start_ii_but_for_the_number_of_lots():
    assert START_III == "start_iii" and START_III in STRATEGIES and THREE.nifty_close == D("0.08")
    assert dataclasses.replace(THREE, strategy=START_II, nifty_three=False) == env(START_II, TE_NIFTY_NEAR="on")
    assert (THREE.most_lots("NIFTY"), THREE.most_lots("SENSEX"), THREE.room("NIFTY"), THREE.room("SENSEX")) == (3, 3, 5, 2)
    assert (THREE.max_day_loss, THREE.max_open, THREE.nifty_oi_exit, THREE.sensex_paper) == (5000, 2, False, True)
    assert THREE.for_day(SENSEX_PAPER_FROM).paper_only == ("SENSEX",)
    assert THREE.one_or_three("NIFTY") and not THREE.one_or_three("SENSEX")
    off = env(START_III, TE_SECOND_LOT="off")
    assert off.most_lots("NIFTY") == 1 and not off.one_or_three("NIFTY")
    for name in set(STRATEGIES) - {START_III}:
        assert env(name).nifty_close is None and not env(name).one_or_three("NIFTY")
    for bad in ({"nifty_close": D("0.08")}, {"strategy": START_III, "nifty_two": True, "nifty_close": D(0)},
                {"strategy": START_III, "nifty_two": True, "nifty_close": D(1)},
                {"strategy": START_III, "nifty_two": True, "nifty_three": True}):
        with pytest.raises(ValueError):
            TradeRules(**bad)


def test_what_it_says_about_itself():
    assert tr.lots_text(THREE) == " (NIFTY 1 when T1 is less than 8% above the price, else 3)"
    assert tr.lots_text(env(START_III, TE_SECOND_LOT="off")) == ""


def test_one_trade_goes_as_with_start_ii():
    """The entry, the first stop, the lock and the end do not know the strategy's name."""
    for path in ([98, 107, 109, 104], [98, 107.5, 111, 125, 131, 118], [97, 90, 79.9]):
        ends = []
        for rules in (TWO, THREE):
            t = TeacherTrade(CallLevels(D(95), D(95), (D(110), D(130)), D(80)), rules, T0, expiry=EXP, underlying="NIFTY")
            quote = lambda px: Quote(T0, D(str(px)), D(str(px)), D(str(px)))
            seen = [(t.band_low, t.band_high, t.on_quote(quote(96)))]
            t.bought(D(96), T0, cost=D(1))
            for px in path:
                seen.append((t.on_quote(quote(px), -1), t.state, t.stop, t.end_reason))
            ends.append(seen)
        assert ends[0] == ends[1] and ends[0][-1][1] != OPEN


# ============================================================================= the lots
NEAR = "BUY NIFTY 26000 CE 22 DEC @95 TARGET {}/130 SL 80"      # bought at 98
LOSS3 = (D(18) * D("1.02") + D(98) * D("0.0023")) * 195 + D("47.2")    # three lots from 98 to the stop at 80


def world(tmp_path, mode="real", rules=THREE, cash=60000.0):
    fake = FakeKite(cash=cash)
    return fake, World(tmp_path, mode=mode, rules=rules, wallet=D(str(cash)), broker=_kb(fake) if mode == "real" else None)


CASES = {                              # what changes: (arguments, T1, the day so far, lots, words in the message)
    "far target": (dict(), 110, 0, 3, "(3 lots)"),
    "OI against, index against": (dict(oi=-1, path=lambda b: b), 110, 0, 3, "(3 lots)"),
    "after a loss": (dict(loss=True, oi=0, path=lambda b: b), 110, -1, 3, "(3 lots)"),
    "index ran without OI": (dict(oi=0), 110, 0, 0, None),
    "near target": (dict(), D("105.8"), 0, 1, "1 lot: T1 is less than 8% above the price"),
    "just far enough": (dict(), D("105.85"), 0, 3, "(3 lots)"),
    "three stops would pass the day's limit": (dict(), 110, -(5000 - LOSS3) - D("0.01"), 2, "(2 lots)"),
    "... or just not": (dict(), 110, -(5000 - LOSS3), 3, "(3 lots)"),
    "a near target after losses": (dict(loss=True), D("105.8"), -4000, 1, "1 lot: T1 is less"),
    "offers for two": (dict(n=194), 110, 0, 2, "(2 lots)"),
    "offers for one": (dict(n=129), 110, 0, 1, "1 lot: too little offered for 2 lots"),
}


@MODES
@pytest.mark.parametrize("case", CASES)
def test_one_or_three_lots(tmp_path, monkeypatch, mode, case):
    args, t1, net, lots, words = CASES[case]
    fake, w = world(tmp_path, mode)
    monkeypatch.setattr("tests.test_teacher_close_cash_lots.CALL", NEAR.format(t1))

    async def play():
        w.trader.ensure_day(w.now.date())
        w.trader.book.day_net = D(net)
        live = await called(w, **args)
        assert live.bought_qty == 65 * lots
        watch, = [t for t in w.texts() if "Watching for entry" in t]
        assert "3 lots (195), 1 if T1 is less than 8% above the price, fewer if the day's loss limit," in watch
        if mode == "real":
            assert fake.position == 65 * lots and len([p for p in fake.placed if p["side"] == "BUY"]) == (lots > 0)
        if not lots:
            assert live.trade.end_reason == "index_ran_without_oi"
            return
        assert live.trade.state == OPEN and live.planned_qty == 65 * lots
        if mode == "real":
            assert fake.orders_[live.stop_order]["quantity"] == 65 * lots              # the whole holding is protected
        bought, = [t for t in w.texts() if "✅ Bought" in t]
        assert words in bought
        w.now = T0.replace(hour=15, minute=15)
        await depth_tick(w, 97, bids=[(400, 97)], asks=[(400, 98)], secs=0)
        assert live.trade.state == CLOSED and live.sold_qty == 65 * lots and fake.position == 0
    run(play())


NEED = lambda lots: D(100) * 65 * lots + side_charges("NFO", "BUY", D(100) * 65 * lots) + 50


@pytest.mark.parametrize("cash,lots", [(NEED(3) + 1, 3), (NEED(3) - 1, 2), (NEED(2) - 1, 1), (NEED(1) - 1, 0)])
def test_the_money_may_cover_fewer(tmp_path, cash, lots):
    fake, w = world(tmp_path, cash=float(cash), rules=dataclasses.replace(THREE, wallet_part=None))

    async def play():
        assert (await called(w)).bought_qty == 65 * lots == fake.position
    run(play())


@MODES
def test_the_first_stop_of_an_open_trade_counts(tmp_path, mode):
    """Three open lots leave no room for three more, wherever their stop is now; sold, they do."""
    fake, w = world(tmp_path, mode)

    async def play():
        first = await called(w)
        assert first.held == 195
        w.post(2, CALL2)
        await w.poll()
        second = w.live(2)
        lots = lambda live: w.trader._even_lots(live, None, D(98))
        assert lots(second) == (2, "") and lots(first) == (3, "")    # a call never counts against itself
        first.trade.stop = first.trade.entry + 5
        w.trader.book.day_net = D(4000)                              # today's profit gives no more room
        assert lots(second) == (2, "")
        await depth_tick(w, 98, bids=[(400, 97)], asks=[(400, 98)], secs=1, token=TOKEN2)
        assert second.bought_qty == 130
        first.sold_qty = first.bought_qty
        assert lots(second) == (3, "")
    run(play())


def test_the_price_of_the_order_decides(tmp_path, monkeypatch):
    """Real: the account checks take time. The lots follow the price just before the order, up and down."""
    monkeypatch.setattr("tests.test_teacher_close_cash_lots.CALL", NEAR.format(106))
    for before, now, lots in ((98, 99, 1), (99, 98, 3), (98, 98, 3)):
        (tmp_path / f"{before}-{now}").mkdir()
        fake, w = world(tmp_path / f"{before}-{now}")

        async def play():
            slow = w.trader.broker.funds

            async def funds(contract):
                q = Quote(w.now, D(now), D(now) - 1, D(now), None, ((400, D(now) - 1),), ((400, D(now)),))
                w.feed.latest[contract.token] = q
                return await slow(contract)
            w.trader.broker.funds = funds
            monkeypatch.setattr("tests.test_teacher_close_cash_lots.depth_tick",
                                lambda w, *a, **k: depth_tick(w, before, bids=[(400, before - 1)], asks=[(400, before)], secs=0))
            live = await called(w)
            assert live.bought_qty == 65 * lots == fake.position, (before, now)
        run(play())


@MODES
def test_a_restart_keeps_the_trade(tmp_path, mode):
    fake, w = world(tmp_path, mode)

    async def play():
        live = await called(w)
        w.trader = w.make(_kb(fake) if mode == "real" else None)
        w.trader.ensure_day(w.now.date())
        back = w.live()
        assert back is not live and back.held == 195 and back.trade.state == OPEN and not back.trade.oi_exit
    run(play())


# ============================================================================= the evening check
m = lambda x: dc.money(D(x))


def test_one_strategy_on_paper_beside_the_real_one(tmp_path, quiet, monkeypatch):  # noqa: F811
    monkeypatch.setattr(dc, "EXTRA_FROM", DAY)
    d, folder = go(tmp_path, a_day([98, 104, 109, 110, 100]), cash=30000)
    seen = {}
    for real, paper, lots, name, own in ((START_II, START_III, (2, 3), "Start_III", "Start_II"),
                                         (START_III, START_II, (3, 2), "Start_II", "Start_III")):
        d.strategy = real
        res = seen[real] = dc.check_day(d, folder)
        row, = res["rows"]
        one, = res["beside"]["trades"]
        assert (row["replay"]["lots"], one["lots"]) == lots and res["strategy"] == real and res["beside"]["strategy"] == paper
        assert "extra" not in res and "start_i" not in res
        text = dc.message(res, [])
        assert (f"🧪 {name} on paper (no real money): 1 NIFTY trade (lots {lots[1]}), 1 won. {name} {m(one['net'])}, "
                f"{own} {m(row['replay']['net'])} at the same prices.") in text
        assert "Since" not in text and "Start_I " not in text and "Extra lot" not in text
    a, b = seen[START_II], seen[START_III]
    assert a["beside"]["trades"][0] == b["rows"][0]["replay"] and b["beside"]["trades"][0] == a["rows"][0]["replay"]
    bad = {**a, "day": "2026-12-18", "replay_net": "-100.00", "beside": {**a["beside"], "net": "-150.00"}}
    text = dc.message(a, [bad, {**b, "day": "2026-12-17"}, {**a, "day": "2026-12-15", "strategy": "another"}, {**a, "day": "2026-12-16", "beside": {"failed": "X", "strategy": START_III}}])
    three, two = D(a["beside"]["net"]), D(a["replay_net"])
    assert (f"Since 18 Dec (2 days): Start_III {m(three - 150)}, Start_II {m(two - 100)}. "
            f"Worst day: Start_III {m(-150)}, Start_II {m(-100)}.") in text
    assert json.loads((dc.OUT / f"{DAY}.json").read_text(encoding="utf-8")) == b


def test_start_i_alone_keeps_its_extra_lot(tmp_path, quiet, monkeypatch):  # noqa: F811
    monkeypatch.setattr(dc, "EXTRA_FROM", DAY)
    d, folder = go(tmp_path, a_day([98, 104, 109, 110, 100]))
    assert d.strategy == SENSEX_GUARDIAN
    res = dc.check_day(d, folder)
    assert res["extra"]["trades"][0]["normal_lots"] == 1 and "beside" not in res and "on paper beside" not in dc.message(res, [])


def test_a_failed_paper_run_never_costs_the_day_its_comparison(tmp_path, quiet, monkeypatch):  # noqa: F811
    d, folder = go(tmp_path, a_day([98, 70]))
    d.strategy, good = START_II, dc.replay

    async def bad(day, *a, **k):
        if day.strategy == START_III:
            raise RuntimeError("x")
        return await good(day, *a, **k)
    monkeypatch.setattr(dc, "replay", bad)
    res = dc.check_day(d, folder)
    assert res["rows"][0]["replay"]["net"] and res["beside"] == {"failed": "RuntimeError", "strategy": START_III}
    assert "Start_III on paper: today's result could not be made (RuntimeError)." in dc.message(res, [])


def test_the_strategy_is_read_back_from_the_log(tmp_path):
    reader, trader = ledgers(tmp_path)
    store = tr.Store(trader)
    store.db.execute("INSERT INTO tt_journal(at,mode,call_id,text) VALUES(?,?,?,?)", (
        at("08:50:00").isoformat(), "real", None, f"Trader started in REAL mode: it places orders. Strategy {THREE.strategy}: 1 lot"
        + tr.lots_text(THREE)))
    store.db.close()
    assert dc.load_day(DAY, reader, trader, CH).strategy == START_III
