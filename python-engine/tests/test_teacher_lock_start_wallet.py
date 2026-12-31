"""The owner's two choices of 31 December 2026: the NIFTY profit lock starts at 70% of the way to T1 (TE_NIFTY_LOCK_AT), and one
trade uses at most two thirds of the wallet (TE_WALLET_PART)."""
import asyncio
import dataclasses
import json
import random
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
from fractions import Fraction
from types import SimpleNamespace

import pytest

import teacher_daycheck as dc
import teacher_sensex_rules as sx
import teacher_trader as tr
from teacher_broker import side_charges
from teacher_room import ROOM, T1, WIDE, Twin
from teacher_trade import (CLOSED, EXPIRY_SECOND, OPEN, SELL, SENSEX_GUARDIAN, START_II, START_III, STRATEGIES, USUAL_SECOND,
                           WAITING, CallLevels, Quote, TeacherTrade, TradeRules, to_tick)
from tests.test_teacher_close_cash_lots import Account, called
from tests.test_teacher_day_terms import MODES
from tests.test_teacher_daycheck import CH, DAY, ledgers, quiet, write_archive  # noqa: F401
from tests.test_teacher_extra import a_day
from tests.test_teacher_other_days import EARLY
from tests.test_teacher_room import EXPIRY, T, walk
from tests.test_teacher_sensex_live import TODAY, bought as sensex_bought, env as sensex_env, held as sensex_held, world as sensex_world
from tests.test_teacher_trader import (CALL2, EXP, SYM, T0, TOKEN, TOKEN2, FakeKite, World, _kb,  # noqa: F401
                                       _never_more_sell_orders_than_held, depth_tick, run)

env = lambda name=START_II, **kw: TradeRules.from_env({"TE_STRATEGY": name, **kw}.get)
TWO, THREE = env(), env(START_III)
BEFORE = dict(TE_NIFTY_LOCK_AT="0.8", TE_WALLET_PART="off")
LEVELS = CallLevels(D(84), D(84), (D(104), D(124)), D(60))                    # D = 20


# ============================================================================= the settings
def test_who_has_them_and_that_nothing_else_changes():
    for rules, name in ((TWO, START_II), (THREE, START_III)):
        assert (rules.nifty_protect_at, rules.protect_at, rules.wallet_part) == (D("0.7"), D("0.8"), Fraction(2, 3))
        assert replace(rules, nifty_protect_at=D("0.8"), wallet_part=None) == env(name, **BEFORE)
    for name in set(STRATEGIES) - {START_II, START_III}:
        assert (env(name).nifty_protect_at, env(name).wallet_part) == (D("0.8"), None)
    assert env(TE_NIFTY_LOCK_AT=" ", TE_WALLET_PART="") == TWO
    assert env(SENSEX_GUARDIAN, TE_NIFTY_LOCK_AT="0.75", TE_WALLET_PART="0.5").wallet_part == Fraction(1, 2)
    assert env(TE_WALLET_PART="1").wallet_part == 1
    for bad in (dict(TE_NIFTY_LOCK_AT="70"), dict(TE_NIFTY_LOCK_AT="0.49"), dict(TE_NIFTY_LOCK_AT="0.705"), dict(TE_NIFTY_LOCK_AT="x"),
                dict(TE_WALLET_PART="0"), dict(TE_WALLET_PART="66"), dict(TE_WALLET_PART="2/0"), dict(TE_WALLET_PART="most"),
                dict(TE_WALLET_PART="-1/3")):
        with pytest.raises(ValueError):
            env(**bad)
    paper = sx.rules_for(TWO)
    assert paper.wallet_part is None, "the SENSEX paper runs keep the lots they are judged by"


# ============================================================================= where the NIFTY lock starts
def held(rules=TWO, levels=LEVELS, fill="84", at=T, expiry=EXPIRY, move="0.2", cost="0.8", underlying="NIFTY"):
    t = TeacherTrade(levels, rules, at, expiry=expiry, underlying=underlying)
    t.state = "BUYING"
    t.bought(D(fill), at, D(cost))
    t.movement = lambda _: D(move)
    return t


def test_the_lock_starts_at_seventy_percent():
    new, before = held(), held(env(**BEFORE))
    first = new.stop
    assert walk(new, ["97.95"]) is walk(before, ["97.95"]) is None and new.stop == before.stop == first
    assert walk(new, ["98"]) is walk(before, ["98"]) is None and (new.stop, before.stop) == (D(94), first)      # 4 points behind
    assert walk(new, ["99.95"]) is walk(before, ["99.95"]) is None and (new.stop, before.stop) == (D("95.95"), first)
    assert walk(new, ["100"]) is walk(before, ["100"]) is None and new.stop == before.stop == D(96)             # from 80% on the same
    assert walk(new, ["96"]) == walk(before, ["96"]) == D(96) and new.end_reason == "protected"


def test_a_trade_that_turns_at_seventy_five_percent_is_a_profit_now():
    path = ["90", "99", "96", "95", "90", "80", "70", "65"]
    assert walk(held(), path) == D(95) and walk(held(env(**BEFORE)), path) == D(65)


def test_never_below_the_buy_plus_costs():
    near = CallLevels(D(84), D(84), (D(89), D(100)), D(60))                          # D = 5: 70% is 3.50
    t = held(levels=near)
    assert walk(t, ["87.45"]) is None and t.stop < 84
    assert walk(t, ["87.50"]) is None and t.stop == D(86)
    dear = held(levels=near, cost="3.60")                                            # 70% of the way does not pay the costs yet
    assert walk(dear, ["87.60"]) is None and dear.stop < 84


@pytest.mark.parametrize("rules", [TWO, THREE])
def test_every_sensex_trade_starts_its_lock_as_before(rules):
    lock_at = lambda r, day=TODAY, underlying="SENSEX": TeacherTrade(LEVELS, r, T0, expiry=day, underlying=underlying).lock_at
    assert lock_at(rules) == EXPIRY_SECOND.lock_at and lock_at(rules, TODAY + timedelta(days=3)) == USUAL_SECOND.lock_at == D("0.8")
    assert lock_at(replace(rules, sensex_five=False, sensex_steps=False, sensex_second=False)) == D("0.8")
    assert lock_at(rules, underlying="NIFTY") == lock_at(rules, TODAY + timedelta(days=3), "NIFTY") == D("0.7")
    old = replace(rules, nifty_protect_at=D("0.8"))
    for seed in range(12):
        rnd, x = random.Random(seed), 250.0
        a, b = (sensex_held(TODAY if seed % 2 else TODAY + timedelta(days=3), rules=r, entry=250, sl=216, t1=300) for r in (rules, old))
        for i in range(300):
            x = max(100.0, x + rnd.choice([-6, -3, -1, 1, 3, 7]))
            q = Quote(T0 + timedelta(seconds=i + 1), D(str(x)), D(str(x)), D(str(x + 1)))
            assert ([z.kind for z in a.on_quote(q)], a.stop, a.state) == ([z.kind for z in b.on_quote(q)], b.stop, b.state)
            if a.state != OPEN:
                break


def by_hand(fill, cost, targets, stop, move, early, today, bids, start):
    """The whole NIFTY lock written again from its description, starting at this share of the way."""
    gap, floor, peak, stops = targets[0] - fill, fill + max(D(2), cost + D("0.05")), fill, []
    second = targets[1] if len(targets) > 1 else targets[0] + gap
    share = D("0.75") if today else D(1) if gap < 7 else D("0.85") if early else D("0.75")
    for i, b in enumerate(bids):
        if b <= stop:
            return i, stops
        peak = max(peak, b)
        if peak >= fill + gap * start and peak > floor:
            least = max(gap / 10, D("1.5"))
            if peak < targets[0]:
                level = peak - (D(2) if gap < 10 else D(4) if gap <= 20 else max(least, D(4)))
            else:
                behind = max(least, 14 * move)
                if gap < 7 and peak < fill + 20:
                    behind = min(behind, max(gap, D("1.5")))
                level = max(fill + gap * share, peak - behind)
                if peak >= second:
                    level = max(level, (targets[0] + second) / 2)
            level = to_tick(max(level, floor), D("0.05"))
            if level > stop:
                if b <= level:
                    return i, stops
                stop = level
        stops.append(stop)
    return None, stops


@pytest.mark.parametrize("seed", range(30))
def test_random_paths_match_the_description_across_restarts(seed):
    rnd, earlier = random.Random(7000 + seed), 0
    for _ in range(25):
        entry, d = D(rnd.randrange(20, 250)), D(rnd.choice([5, 6, 7, 8, 10, 15, 20, 25]))
        targets = tuple(entry + n * d for n in range(1, rnd.choice([2, 3, 4])))
        lv = CallLevels(entry, entry, targets, (entry * D("0.6")).quantize(D(1)))
        early, today = rnd.random() < .5, rnd.random() < .3
        at = EARLY if early else T
        kw = dict(expiry=at.date() if today else EXPIRY, underlying="NIFTY")
        fill = entry - D(rnd.randrange(0, 30)) / 20
        cost, move = D(rnd.randrange(5, 150)) / 100, D(rnd.randrange(1, 40)) / 20
        x, bids = fill, []
        for _ in range(rnd.randrange(20, 160)):
            x = max(D("0.05"), x + D(rnd.randrange(-22, 30)) / 20 * (1 + d / 15))
            bids.append(to_tick(x, D("0.05")))
        t = held(TWO, lv, fill, at, kw["expiry"], move, cost)
        want, got, stops = by_hand(fill, cost, targets, t.stop, move, early, today, bids, D("0.7")), None, []
        earlier += want != by_hand(fill, cost, targets, t.stop, move, early, today, bids, D("0.8"))
        for i, b in enumerate(bids):
            was = t.stop
            if any(a.kind == SELL for a in t.on_quote(Quote(at + timedelta(seconds=i), b, b, b + D("0.10")))):
                got = i
                break
            assert t.stop >= was
            stops.append(t.stop)
            if rnd.random() < .2:
                snap, known = json.loads(json.dumps(t.snapshot())), t.move is not None
                t = TeacherTrade(lv, TWO, at, **kw)
                t.restore(snap)
                t.movement = (lambda _: D(99)) if known else (lambda _: move)
        assert (got, stops) == want
    assert earlier, "70% and 80% must differ somewhere"


def test_the_locks_followed_beside_a_trade_start_as_they_did():
    for kind, start in ((WIDE, "0.8"), (T1, "0.8"), (ROOM, "0.7")):
        assert Twin(kind, LEVELS, TWO, T, expiry=EXPIRY, movement=lambda _: None).trade.lock_at == D(start), kind


# ============================================================================= how much of the wallet one trade may use
COST = lambda lots, px=98, lot=65, ex="NFO": D(px) * lot * lots + side_charges(ex, "BUY", D(px) * lot * lots)
WALLET = lambda lots, **kw: COST(lots, **kw) * 3 / 2                       # the smallest wallet for so many lots
FREE = {"NIFTY": lambda lots: D(100) * 65 * lots + side_charges("NFO", "BUY", D(100) * 65 * lots) + 50}


def world(tmp_path, mode="real", rules=TWO, cash=60000, fake=None):
    tmp_path.mkdir(exist_ok=True)
    fake = fake or FakeKite(cash=float(cash))
    return fake, World(tmp_path, mode=mode, rules=rules, wallet=D(str(cash)), broker=_kb(fake) if mode == "real" else None)


@MODES
@pytest.mark.parametrize("rules,cash,lots,words", [
    (TWO, WALLET(2) + 1, 2, "(2 lots)"), (TWO, WALLET(2) - 1, 1, "(1 lot: 2 would use more than 2/3 of the wallet)"),
    (TWO, WALLET(1) + 1, 1, None), (TWO, WALLET(1) - 1, 0, None),
    (THREE, WALLET(3) + 1, 3, "(3 lots)"), (THREE, WALLET(3) - 1, 2, "(2 lots: 3 would use more than 2/3 of the wallet)"),
    (THREE, WALLET(2) - 1, 1, "(1 lot: 2 would use more than 2/3 of the wallet)"),
    (env(TE_WALLET_PART="off"), WALLET(2) - 1, 2, "(2 lots)"), (env(TE_WALLET_PART="1/2"), WALLET(2) + 1, 1, "1/2 of the wallet"),
])
def test_fewer_lots_until_the_trade_fits(tmp_path, mode, rules, cash, lots, words):
    fake, w = world(tmp_path, mode, rules, cash)

    async def play():
        live = await called(w)
        assert live.bought_qty == 65 * lots and live.buy_value == 98 * 65 * lots
        if mode == "real":
            assert fake.position == 65 * lots and [p["quantity"] for p in fake.placed if p["side"] == "BUY"] == [65 * lots] * (lots > 0)
        if rules.wallet_part and lots:
            assert COST(lots) <= cash * D(rules.wallet_part.numerator) / rules.wallet_part.denominator
        if words:
            assert words in next(t for t in w.texts() if "✅ Bought" in t)
        if not lots:
            assert live.trade.end_reason == "one_lot_is_too_much_of_the_wallet" and live.trade.state not in (WAITING, OPEN)
            said, = [t for t in w.texts() if "Skipped" in t]
            assert f"🚫 Skipped {live.label()}: one lot costs {tr.money(COST(1))}, more than 2/3 of the wallet ({tr.money(cash)})." in said
            await depth_tick(w, 96, bids=[(400, 95)], asks=[(400, 96)])                 # the call is over: no buy later either
            assert not live.bought_qty and not fake.placed
    run(play())


@MODES
def test_without_the_money_for_one_lot_it_says_so(tmp_path, mode):
    fake, w = world(tmp_path, mode, cash=FREE["NIFTY"](1) - 1)

    async def play():
        live = await called(w)
        assert live.trade.end_reason == "not_enough_money" and not fake.placed
        assert any("not enough money" in t for t in w.texts()) and not any("of the wallet (" in t for t in w.texts())
    run(play())


def test_the_price_on_offer_counts_not_the_limit(tmp_path):
    """The order's limit is 100, two lots are offered at 98 and 98.50: what they cost is what counts."""
    cost = D("98.25") * 130
    cost += side_charges("NFO", "BUY", cost)
    for n, (cash, lots) in enumerate(((cost * 3 / 2 + 1, 2), (cost * 3 / 2 - 1, 1))):
        fake, w = world(tmp_path / str(n), cash=cash)

        async def play():
            w.trader.broker.funds, real = None, w.trader.broker.funds

            async def funds(c):
                w.feed.latest[TOKEN] = Quote(w.now, D(98), D(97), D(98), None, ((400, D(97)),), ((65, D(98)), (400, D("98.5"))))
                return await real(c)
            w.trader.broker.funds = funds
            assert (await called(w)).bought_qty == 65 * lots
        run(play())


@MODES
def test_the_money_in_the_other_trade_belongs_to_the_wallet(tmp_path, mode):
    """25,000: two lots of the first call cost 12,770, the free 12,230 alone would allow one lot of 8,153 at most."""
    class Two(Account):
        async def positions(self):
            rows = {}
            for t in self.trades_:
                r = rows.setdefault(t["tradingsymbol"], {"tradingsymbol": t["tradingsymbol"], "exchange": "NFO", "product": "MIS",
                                                         "quantity": 0, "overnight_quantity": 0,
                                                         "average_price": t["average_price"]})
                r["quantity"] += t["quantity"] * (1 if t["transaction_type"] == "BUY" else -1)
            return {"net": list(rows.values())}
    fake, w = world(tmp_path, mode, cash=25000, fake=Two(cash=25000.0))

    async def play():
        first = await called(w)
        assert first.bought_qty == 130
        size, seen = w.trader._wallet_size, []
        w.trader._wallet_size = lambda funds: seen.append((funds, size(funds))) or seen[-1][1]
        w.post(2, CALL2.replace("@95", "@80").replace("110/130 SL 80", "95/110 SL 60"))
        await w.poll()
        await depth_tick(w, 83, bids=[(400, 82)], asks=[(400, 83)], token=TOKEN2)
        second = w.live(2)
        assert second.bought_qty == 130, "10,790 is more than 2/3 of the free money, but not of the wallet"
        (free, wallet), = seen
        assert 12200 < free < 12300 and 24960 < wallet <= 25000 and COST(2, 83) * 3 > 2 * free
    run(play())


def test_a_profit_of_the_day_is_not_counted(tmp_path):
    """Zerodha's free cash (real) already leaves it out, the paper wallet does not."""
    for n, (mode, free, net, wallet) in enumerate((("paper", 28000, 3000, 25000), ("paper", 22000, -3000, 22000), ("paper", 25000, 0, 25000),
                                                   ("real", 25000, 3000, 25000), ("real", 22000, -3000, 22000))):
        _, w = world(tmp_path / str(n), mode, cash=25000)

        async def play():
            w.trader.ensure_day(w.now.date())
            w.trader.book.day_net = D(net)
            assert w.trader._wallet_size(D(free)) == wallet
            part, whole, sold = (SimpleNamespace(buy_value=D(12000), bought_qty=120, held=h) for h in (40, 120, 0))
            w.trader.live = {"a": part, "b": whole, "c": sold, "d": SimpleNamespace(buy_value=D(0), bought_qty=0, held=0)}
            assert w.trader._wallet_size(D(free)) == wallet + 16000, "a trade sold in part counts with what is left of it"
        run(play())


@MODES
@pytest.mark.parametrize("cash,lots", [(100000, 3), (22600, 3), (22400, 2), (15100, 2), (14900, 1), (7600, 1), (7400, 0)])
def test_a_sensex_call_on_its_expiry_day_too(tmp_path, mode, cash, lots):
    """One lot of 20 at 250 costs about 5,007."""
    w = sensex_world(tmp_path, mode, TODAY, rules=sensex_env(), cash=cash)
    if w.fake:
        w.fake.cash = float(cash)

    async def play():
        live = await sensex_bought(w)
        assert live.held == 20 * lots and (lots or live.trade.end_reason == "one_lot_is_too_much_of_the_wallet")
        if lots:
            assert COST(lots, 250, 20, "BFO") * 3 <= 2 * cash
    run(play())


def test_the_messages_say_it(tmp_path):
    for n, (rules, said) in enumerate(((TWO, True), (env(TE_WALLET_PART="off"), False), (env(SENSEX_GUARDIAN), False))):
        _, w = world(tmp_path / str(n), "paper", rules)

        async def play():
            await called(w)
            watch, = [t for t in w.texts() if "Watching for entry" in t]
            assert (", never more than 2/3 of the wallet, between" in watch) is said and ",," not in watch
        run(play())


# ============================================================================= the evening check
def spoken(rules, read_all=True):
    """The trader's real start message."""
    class Said(Exception):
        pass

    async def say(text):
        raise Said(text)
    app = object.__new__(tr.Runtime)
    app.rules, app.s, app.partner_says = rules, SimpleNamespace(mode="real", read_all=read_all), ""
    app.ensure_bot = lambda: None
    app.trader = SimpleNamespace(rules=rules, day=DAY, ensure_day=lambda day: None, say=say)
    with pytest.raises(Said) as said:
        asyncio.run(app.run())
    return str(said.value)


@pytest.mark.parametrize("kw,words", [
    ({}, " The NIFTY profit lock starts at 70% of the way to T1. 2/3 of the wallet at most in one trade."),
    (BEFORE, None), (dict(TE_NIFTY_LOCK_AT="0.75", TE_WALLET_PART="off"), " starts at 75% of the way to T1."),
    (dict(TE_NIFTY_LOCK_AT="0.8", TE_WALLET_PART="1/2"), " 1/2 of the wallet at most in one trade.")])
def test_a_day_is_replayed_with_the_rules_it_had(tmp_path, quiet, kw, words):  # noqa: F811
    text = spoken(env(**kw))
    assert words in text if words else "profit lock starts at" not in text and "in one trade" not in text
    d = dc.load_day(DAY, *ledgers(tmp_path, posts=(), extra=[("08:50:00", text)]), CH)
    for setting in ({}, BEFORE, dict(TE_NIFTY_LOCK_AT="0.9", TE_WALLET_PART="1/3")):
        assert dc.day_rules(d, setting.get) == env(**kw), "the day decides, not the setting of now"


def test_the_days_before_have_the_rules_of_then(tmp_path, quiet):  # noqa: F811
    old = f"Trader started in REAL mode: it places orders. Strategy {START_II}: 1 lot. Roomier NIFTY profit lock: ON, {tr.CLOSER} 7 points away."
    d = dc.load_day(DAY, *ledgers(tmp_path, posts=(), extra=[("08:50:00", old), ("16:58:00", spoken(TWO))]), CH)
    assert (d.lock_at, d.wallet_part) == ("0.8", "off") and dc.day_rules(d, {}.get).nifty_protect_at == D("0.8")
    d.lock_at = d.wallet_part = None                                                   # (not known: the settings of now)
    assert dc.day_rules(d, {}.get).nifty_protect_at == D("0.7") and dc.day_rules(d, {}.get).wallet_part == Fraction(2, 3)


@pytest.mark.parametrize("real", [START_II, START_III])
def test_the_paper_runs_of_the_evening(tmp_path, quiet, real):  # noqa: F811
    """Bought at 96, T1 110: up to 106 (71%) and back. The strategy and the one beside it sell in profit, the old lock at the stop."""
    call = "BUY NIFTY 26000 CE 22 DEC @95 TARGET 110/130 SL 80"
    d = dc.load_day(DAY, *ledgers(tmp_path, posts=((1, "new", call, None),), trade=False, extra=[("08:50:00", spoken(env(real)))]), CH)
    d.cash = D(30000)
    folder = write_archive(tmp_path / "ticks", a_day([99, 106, 103, 100, 97, 92, 86, 79]))
    res = dc.check_day(d, folder)
    new, (old,), (other,) = res["rows"][0]["replay"], res["old_lock"]["trades"], res["beside"]["trades"]
    assert res["trouble"] == [] and D(new["net"]) > 0 > D(old["net"]) and D(new["sell"]) > 96 > D(old["sell"])
    assert other["sell"] == new["sell"] and new["lots"] == old["lots"] == (2 if real == START_II else 3) == 5 - other["lots"]
    d.cash = D(27000)                                                              # three lots, 18,763, are more than 2/3 of that
    res = dc.check_day(d, folder)
    assert {res["rows"][0]["replay"]["lots"], res["old_lock"]["trades"][0]["lots"], res["beside"]["trades"][0]["lots"]} == {2}


# ============================================================================= a trade changed by hand while the trader was off
class TakenOver(Account):
    """The day trade (MIS) became an overnight one (NRML) by hand, with more lots, and its stop order was cancelled."""
    kept = 0

    async def positions(self):
        rows = (await super().positions())["net"]
        return {"net": rows + ([{"tradingsymbol": SYM, "exchange": "NFO", "product": "NRML", "quantity": self.kept,
                                 "overnight_quantity": 0, "average_price": 98.0}] if self.kept else [])}


def test_a_restart_never_sells_what_was_made_an_overnight_position(tmp_path):
    fake, w = world(tmp_path, cash=60000, fake=TakenOver(cash=60000.0))

    async def play():
        live = await called(w)
        assert live.bought_qty == 130 == fake.position and fake.orders_[live.stop_order]["status"] == "TRIGGER PENDING"
        fake.orders_[live.stop_order].update(status="CANCELLED", pending_quantity=0)
        fake.position, fake.kept = 0, 325
        before = len(fake.placed)

        async def go_on(prices):
            for px in prices:
                await depth_tick(w, px, bids=[(400, px)], asks=[(400, px + 1)], secs=3)
                w.trader.last_stop_check = w.trader.old_next = 0.0
                for lv in w.trader.live.values():
                    lv.next_retry = lv.next_protect = 0.0
                await w.trader.clock_tick()
        w.trader = w.make(_kb(fake))                                   # started again the same day ...
        w.trader.ensure_day(w.now.date())
        await go_on([97, 90, 79, 60, 50, 75, 99, 120])                 # ... far below the stop, and far above
        w.now = T0.replace(hour=15, minute=20)
        await go_on([70, 60, 70])                                      # ... after the time every trade is sold
        assert len(fake.placed) == before and (fake.position, fake.kept) == (0, 325)
        fake.orders_.clear()                                           # the next morning
        w.now = (T0 + timedelta(days=1)).replace(hour=9, minute=16)
        w.trader = w.make(_kb(fake))
        w.trader.ensure_day(w.now.date())
        await go_on([60, 50, 70, 120, 79])
        row, = w.store.trades("real", T0.date())
        assert len(fake.placed) == before and json.loads(row["snap"])["state"] == CLOSED and row["net"] is not None
        assert w.trader.book.day_net == 0, "it is booked on its own day, as an estimate"
    run(play())
