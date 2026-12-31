"""Start_II (start_ii, 27 Dec 2026): Start_I with other NIFTY rules on real money (two lots; one when T1 is less than 8%
above the price only with TE_NIFTY_NEAR=on; no open interest exit, 5 points of room to T1). Its SENSEX rules:
test_teacher_sensex_live.py. What trades on paper beside it: test_teacher_start_iii.py."""
import dataclasses
from decimal import Decimal as D

import pytest

import teacher_daycheck as dc
import teacher_trader as tr
from teacher_broker import side_charges
from teacher_sensex_rules import rules_for
from teacher_trade import (BUY, CANCELLED, CLOSED, GUARDIANS, OPEN, SELL, SENSEX_GUARDIAN, SENSEX_PAPER_FROM, START_II,
                           START_III, STRATEGIES, WAITING, CallLevels, Quote, TeacherTrade, TradeRules)
from tests.test_teacher_close_cash_lots import called
from tests.test_teacher_day_terms import MODES
from tests.test_teacher_daycheck import CH, DAY, at, ledgers
from tests.test_teacher_trader import EXP, T0, FakeKite, World, _kb, depth_tick, run

env = lambda name, **kw: TradeRules.from_env({"TE_STRATEGY": name, **kw}.get)
ONE, TWO, OLD = env(SENSEX_GUARDIAN), env(START_II, TE_NIFTY_NEAR="on"), env(START_II)      # OLD: as it trades


# ============================================================================= the settings
def test_it_is_start_i_but_for_its_nifty_and_sensex_rules():
    assert START_II == "start_ii" and START_II in STRATEGIES and TWO.smarter and TWO.pinnacle and TWO.stretch3
    assert dataclasses.replace(TWO, strategy=SENSEX_GUARDIAN, nifty_two=False, nifty_min_room=None, nifty_oi_exit=True,
                               close_t1=None, keep_t1=None, nifty_close=None, sensex_second=False, sensex_steps=False, sensex_five=False, sensex_lots=1,
                               sensex_real_from=None, sensex_expiry_from=None, nifty_protect_at=D("0.8"), wallet_part=None) == ONE
    assert (TWO.nifty_two, TWO.nifty_min_room, TWO.nifty_oi_exit) == (True, 5, False)
    assert (TWO.most_lots("NIFTY"), TWO.most_lots("SENSEX"), TWO.room("NIFTY"), TWO.room("SENSEX")) == (2, 3, 5, 2)
    assert (TWO.max_day_loss, TWO.max_open, TWO.nifty_room, TWO.sensex_paper, TWO.lots) == (5000, 2, "on", True, 1)
    assert env(START_II, TE_SECOND_LOT="off").most_lots("NIFTY") == 1
    assert TWO.for_day(SENSEX_PAPER_FROM).paper_only == ("SENSEX",)
    for name in set(STRATEGIES) - {START_II, START_III}:
        r = env(name)
        assert (r.nifty_two, r.nifty_min_room, r.nifty_oi_exit) == (False, None, True) and r.room("NIFTY") == r.min_room
    for bad in ({"nifty_two": True}, {"nifty_min_room": D(-1)}, {"strategy": START_II, "lots": 2}):
        with pytest.raises(ValueError):
            TradeRules(**bad)
    assert tr.TraderSettings.from_env({"TE_STRATEGY": START_II}.get).paper_wallet == 25000


def test_the_near_target_rule_and_its_switch():
    assert TWO.nifty_close == D("0.08") and TWO.near_one("NIFTY") and not TWO.near_one("SENSEX") and not TWO.one_or_three("NIFTY")
    assert OLD.nifty_close is None and not OLD.near_one("NIFTY") and OLD.most_lots("NIFTY") == 2
    assert dataclasses.replace(TWO, nifty_close=None) == OLD
    paper = rules_for(TWO)                                                          # the SENSEX paper runs: never there
    assert paper.always_two("SENSEX") and not paper.near_one("SENSEX") and not rules_for(env(START_III)).one_or_three("SENSEX")
    assert env(START_II, TE_NIFTY_NEAR="off") == env(START_II, TE_NIFTY_NEAR="") == OLD
    assert not env(START_II, TE_NIFTY_NEAR="on", TE_SECOND_LOT="off").near_one("NIFTY")                 # one lot always: nothing to decide
    for name in GUARDIANS[:1] + (START_III,):                                       # the switch is Start_II's alone
        assert env(name, TE_NIFTY_NEAR="off") == env(name)
    with pytest.raises(ValueError):
        env(START_II, TE_NIFTY_NEAR="maybe")
    for bad in ({"nifty_close": D("0.08")}, {"strategy": START_II, "nifty_two": True, "nifty_close": D(0)},
                {"strategy": START_II, "nifty_two": True, "nifty_close": D(1)}):
        with pytest.raises(ValueError):
            TradeRules(**bad)


def test_what_it_says_about_itself():
    assert tr.lots_text(TWO) == " (NIFTY 1 when T1 is less than 8% above the price, else 2)"
    assert tr.lots_text(OLD) == " (NIFTY 2 on every call the money and the offers cover)"
    assert tr.lots_text(ONE) == " (up to 3 with OI, depth and cash, 2 after a loss if the index moves our way)"
    assert tr.lots_text(TradeRules()) == tr.lots_text(env(START_II, TE_SECOND_LOT="off")) == ""


# ============================================================================= one trade
def trade(rules, underlying="NIFTY", t1=110, stop=80, high=95):
    return TeacherTrade(CallLevels(D(95), D(high), (D(t1), D(t1 + 20)), D(stop)), rules, T0, expiry=EXP, underlying=underlying)


def quote(px, bid=None):
    return Quote(T0, D(str(px)), D(str(px if bid is None else bid)), D(str(px)))


def test_the_room_to_the_first_target_and_to_the_stop():
    for rules, high, low in ((ONE, 100, 95), (TWO, 98, 95)):
        t = trade(rules, t1=103)
        assert (t.band_high, t.band_low) == (min(high, 101), low)
    assert trade(TWO, stop=92).band_low == 97 and trade(ONE, stop=92).band_low == 95
    for t1, state in ((100, WAITING), (99, CANCELLED)):               # T1 five points over the call is the least
        t = trade(TWO, t1=t1)
        assert t.state == state and trade(ONE, t1=t1).state == WAITING
    assert t.end_reason == "no_room_to_buy" and trade(TWO, "SENSEX", t1=99).state == WAITING
    chase = trade(TWO, t1=106)                                        # above the band: halfway, never nearer than 5
    assert chase.on_quote(quote(100.6)) == []
    assert chase.on_quote(quote(100.5))[0].kind == BUY and chase.band_high == D("100.50")
    near = trade(TWO, t1=104)
    assert near.on_quote(quote(99.5)) == [] and near.on_quote(quote(99))[0].kind == BUY


def test_sensex_keeps_start_is_rules():
    one, two = trade(ONE, "SENSEX"), trade(TWO, "SENSEX")
    assert one.guardian and two.guardian and not trade(TWO).guardian and trade(TWO).room and not two.room
    assert (one.band_low, one.band_high, one.oi_exit) == (two.band_low, two.band_high, two.oi_exit) == (95, 100, True)


def test_no_open_interest_exit_on_nifty_only():
    def fallen(rules, underlying):
        t = trade(rules, underlying)
        t.on_quote(quote(96))
        t.bought(D(96), T0, cost=D(1))
        return t, t.on_quote(quote(81.9), -1)
    for rules, underlying, sold in ((ONE, "NIFTY", True), (TWO, "NIFTY", False), (ONE, "SENSEX", True), (TWO, "SENSEX", True)):
        t, acts = fallen(rules, underlying)
        assert [a.kind for a in acts] == ([SELL] if sold else []) and (t.end_reason == "oi_exit") == sold, (rules.strategy, underlying)
    t, _ = fallen(TWO, "NIFTY")
    assert t.on_quote(quote(80), -1)[0].reason == t.stop_reason == "stop"             # the stop still sells


def test_the_lock_is_start_is():
    """But for where it starts (TE_NIFTY_LOCK_AT: test_teacher_lock_start_wallet)."""
    for path in ([98, 107, 109, 104], [98, 107.5, 111, 125, 131, 118], [97, 107.2, 105, 103]):
        ends = []
        for rules in (ONE, dataclasses.replace(TWO, nifty_protect_at=ONE.protect_at)):
            t = trade(rules)
            t.on_quote(quote(96))
            t.bought(D(96), T0, cost=D(1))
            stops = []
            for px in path:
                t.on_quote(quote(px), 1)
                stops.append((t.state, t.stop, t.end_reason))
            ends.append(stops)
        assert ends[0] == ends[1] and ends[0][-1][0] != OPEN


# ============================================================================= the lots
CASES = {                              # what changes: (arguments, rules, lots, words in the message)
    "OI for it": (dict(oi=1), TWO, 2, "(2 lots)"),
    "OI neutral, index against": (dict(oi=0, path=lambda b: b), TWO, 2, "(2 lots)"),
    "OI against, index against": (dict(oi=-1, path=lambda b: b), TWO, 2, "(2 lots)"),
    "after a loss": (dict(loss=True, path=lambda b: b), TWO, 2, "(2 lots)"),
    "after a loss, OI against": (dict(loss=True, oi=-1, path=lambda b: b), TWO, 2, "(2 lots)"),
    "index weak": (dict(path=lambda b: 180 - b + (900 if b == 105 else 0)), TWO, 2, "(2 lots)"),
    "no index minute": (dict(oi=0, minute=False), TWO, 2, "(2 lots)"),
    "index ran without OI": (dict(oi=0), TWO, 0, None),               # Start_I's filter stays
    "thin": (dict(n=129), TWO, 1, "too little offered for 2 lots"),
    "just enough offered": (dict(n=130), TWO, 2, "(2 lots)"),
    "one lot always": (dict(), env(START_II, TE_SECOND_LOT="off"), 1, None),
    "Start_I": (dict(), ONE, 3, "3 lots: OI favours it"),
}


@MODES
@pytest.mark.parametrize("case", CASES)
def test_two_lots_on_every_call(tmp_path, mode, case):
    args, rules, lots, words = CASES[case]
    fake = FakeKite(cash=60000.0)
    w = World(tmp_path, mode=mode, rules=rules, wallet=D(60000), broker=_kb(fake) if mode == "real" else None)

    async def play():
        live = await called(w, **args)
        assert live.bought_qty == 65 * lots
        watch, = [t for t in w.texts() if "Watching for entry" in t]
        assert ("2 lots (130), 1 if T1 is less than 8% above the price or the money or the offers do not cover 2," in watch
                ) == (rules is TWO)
        if mode == "real":
            assert fake.position == 65 * lots and len([p for p in fake.placed if p["side"] == "BUY"]) == (lots > 0)
        if not lots:
            assert live.trade.end_reason == "index_ran_without_oi"
            return
        assert live.trade.state == OPEN and live.planned_qty == 65 * lots
        if mode == "real":
            assert fake.orders_[live.stop_order]["quantity"] == 65 * lots              # the whole holding is protected
        bought, = [t for t in w.texts() if "✅ Bought" in t]
        assert words is None or words in bought
        w.now = T0.replace(hour=15, minute=15)
        await depth_tick(w, 97, bids=[(400, 97)], asks=[(400, 98)], secs=0)
        assert live.trade.state == CLOSED and live.sold_qty == 65 * lots and fake.position == 0
    run(play())


NEAR = "BUY NIFTY 26000 CE 22 DEC @95 TARGET {}/130 SL 80"      # bought at 98: 8% above it is 105.84
CLOSE = {                              # (arguments, T1, rules, the day so far, lots, words in the message)
    "near": (dict(), D("105.8"), TWO, 0, 1, "(1 lot: T1 is less than 8% above the price)"),
    "just far enough": (dict(), D("105.85"), TWO, 0, 2, "(2 lots)"),
    "near, after a loss, OI against": (dict(loss=True, oi=-1, path=lambda b: b), D("105.8"), TWO, -4000, 1, "(1 lot: T1 is less"),
    "near and thin": (dict(n=129), D("105.8"), TWO, 0, 1, "(1 lot: T1 is less"),
    "far and thin": (dict(n=129), D("105.85"), TWO, 0, 1, "(1 lot: too little offered for 2 lots)"),
    "far, near the day's limit": (dict(loss=True), 110, TWO, -4999, 2, "(2 lots)"),       # Start_III's third lot only
    "near, index ran without OI": (dict(oi=0), D("105.8"), TWO, 0, 0, None),
    "near, switched off": (dict(), D("105.8"), OLD, 0, 2, "(2 lots)"),
}


@MODES
@pytest.mark.parametrize("case", CLOSE)
def test_one_lot_when_the_first_target_is_near(tmp_path, monkeypatch, mode, case):
    args, t1, rules, net, lots, words = CLOSE[case]
    fake = FakeKite(cash=60000.0)
    w = World(tmp_path, mode=mode, rules=rules, wallet=D(60000), broker=_kb(fake) if mode == "real" else None)
    monkeypatch.setattr("tests.test_teacher_close_cash_lots.CALL", NEAR.format(t1))

    async def play():
        w.trader.ensure_day(w.now.date())
        w.trader.book.day_net = D(net)
        live = await called(w, **args)
        assert live.bought_qty == 65 * lots
        if mode == "real":
            assert fake.position == 65 * lots and len([p for p in fake.placed if p["side"] == "BUY"]) == (lots > 0)
        if not lots:
            assert live.trade.end_reason == "index_ran_without_oi"
            return
        assert live.trade.state == OPEN and live.planned_qty == 65 * lots
        if mode == "real":
            assert fake.orders_[live.stop_order]["quantity"] == 65 * lots
        bought, = [t for t in w.texts() if "✅ Bought" in t]
        assert words in bought
        w.now = T0.replace(hour=15, minute=15)
        await depth_tick(w, 97, bids=[(400, 97)], asks=[(400, 98)], secs=0)
        assert live.trade.state == CLOSED and live.sold_qty == 65 * lots and fake.position == 0
    run(play())


def test_exactly_eight_percent_is_far_enough(tmp_path):
    w = World(tmp_path, mode="paper", rules=TWO, wallet=D(60000))

    async def play():
        live = await called(w)                                     # T1 110, the ask at 98
        at = lambda ask: Quote(w.now, D(90), D(90), D(ask), None, None, None)
        lots = lambda ask, limit=D(90): w.trader._even_lots(live, at(ask) if ask else None, limit)
        assert D(110) / D("1.08") > D("101.85")
        assert lots("101.85") == (2, "") and lots("101.90")[0] == 1       # the ask decides, not the last price or the bid
        assert lots(None, D("101.90"))[0] == 1 and lots(None) == (2, "")  # no price now: the limit of the order
        live.levels = dataclasses.replace(live.levels, targets=(D(108), D(130)))
        assert lots("100") == (2, "") and lots("100.05")[0] == 1
    run(play())


def test_the_price_of_the_order_decides_near_or_not(tmp_path, monkeypatch):
    """Real: the account checks take time. The lots follow the price just before the order, up and down."""
    monkeypatch.setattr("tests.test_teacher_close_cash_lots.CALL", NEAR.format(106))
    for before, now, lots in ((98, 99, 1), (99, 98, 2), (98, 98, 2), (99, 99, 1)):
        (tmp_path / f"{before}-{now}").mkdir()
        fake = FakeKite(cash=60000.0)
        w = World(tmp_path / f"{before}-{now}", mode="real", rules=TWO, wallet=D(60000), broker=_kb(fake))

        async def play():
            slow = w.trader.broker.funds

            async def funds(contract):
                w.feed.latest[contract.token] = Quote(w.now, D(now), D(now) - 1, D(now), None, ((400, D(now) - 1),),
                                                      ((400, D(now)),))
                return await slow(contract)
            w.trader.broker.funds = funds
            monkeypatch.setattr("tests.test_teacher_close_cash_lots.depth_tick",
                                lambda w, *a, **k: depth_tick(w, before, bids=[(400, before - 1)], asks=[(400, before)], secs=0))
            live = await called(w)
            assert live.bought_qty == 65 * lots == fake.position, (before, now)
            assert ("T1 is less than 8%" in [t for t in w.texts() if "✅ Bought" in t][0]) == (lots == 1)
        run(play())


NEED = lambda lots: D(100) * 65 * lots + side_charges("NFO", "BUY", D(100) * 65 * lots) + 50


@pytest.mark.parametrize("cash,lots", [(60000, 2), (NEED(2) + 1, 2), (NEED(2) - 1, 1), (NEED(1) + 1, 1), (NEED(1) - 1, 0)])
def test_the_money_decides_between_two_one_and_none(tmp_path, cash, lots):
    fake = FakeKite(cash=float(cash))
    w = World(tmp_path, mode="real", rules=dataclasses.replace(TWO, wallet_part=None), broker=_kb(fake))

    async def play():
        assert (await called(w)).bought_qty == 65 * lots == fake.position
        assert any("1 lot: not enough money for 2" in t for t in w.texts()) == (lots == 1)
        assert any("not enough money. Free" in t for t in w.texts()) == (lots == 0)
    run(play())


@MODES
def test_a_day_that_gave_back_half_still_asks_open_interest(tmp_path, mode):
    for oi, lots in ((1, 2), (0, 0), (-1, 0)):
        fake = FakeKite(cash=60000.0)
        (tmp_path / str(oi)).mkdir()
        w = World(tmp_path / str(oi), mode=mode, rules=TWO, wallet=D(60000), broker=_kb(fake) if mode == "real" else None)

        async def play():
            w.trader.ensure_day(w.now.date())
            w.trader.book.gave_back = True
            assert (await called(w, oi=oi, path=lambda b: b if oi <= 0 else 180 - b)).bought_qty == 65 * lots
        run(play())


@MODES
def test_the_day_limit_and_a_restart_are_as_before(tmp_path, mode):
    fake = FakeKite(cash=60000.0)
    w = World(tmp_path, mode=mode, rules=TWO, wallet=D(60000), broker=_kb(fake) if mode == "real" else None)

    async def play():
        live = await called(w)
        assert live.held == 130
        w.trader = w.make(_kb(fake) if mode == "real" else None)
        w.trader.ensure_day(w.now.date())
        back = w.live()
        assert back is not live and back.held == 130 and back.trade.state == OPEN and not back.trade.oi_exit
        assert back.trade.band_high == live.trade.band_high
        w.trader.book.halt()
        w.post(2, "BUY NIFTY 26100 CE 22 DEC @95 TARGET 110/130 SL 80")
        await w.poll()
        assert f"{CH}:2" not in w.trader.live
    run(play())


def test_the_strategy_is_read_back_from_the_log(tmp_path):
    reader, trader = ledgers(tmp_path)
    store = tr.Store(trader)
    store.db.execute("INSERT INTO tt_journal(at,mode,call_id,text) VALUES(?,?,?,?)", (
        at("08:50:00").isoformat(), "real", None, f"Trader started in REAL mode: it places orders. Strategy {TWO.strategy}: 1 lot"
        + tr.lots_text(TWO)))
    store.db.close()
    assert dc.load_day(DAY, reader, trader, CH).strategy == START_II
