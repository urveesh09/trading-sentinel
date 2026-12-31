"""TE_OTHER_DAYS_LOCK (30 Dec 2026): on days that are not the option's expiry day, once T1 is reached the stop holds T1 itself
when it is close to our price, else 85% of the way when the buy was before 10:00."""
import asyncio
import json
import random
from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal as D

import pytest

import teacher_daycheck as dc
import teacher_trader as tr
from teacher_room import ROOM, T1, WIDE, Twin
from teacher_trade import (BUYING, IST, OPEN, SELL, SENSEX_GUARDIAN, START_II, START_III, CallLevels, Quote,
                           TeacherTrade, TradeRules, to_tick)
from tests.test_teacher_daycheck import CH, DAY, ledgers, quiet, write_archive  # noqa: F401
from tests.test_teacher_extra import a_day
from tests.test_teacher_old_lock import BACK, CLOSE as CALL_CLOSE
from tests.test_teacher_real_execution import SlowKite
from tests.test_teacher_room import EXPIRY, ON, T, WATCH, bid, restart, row, start, world
from tests.test_teacher_trader import _never_more_sell_orders_than_held, run  # noqa: F401

KEEP = replace(ON, keep_t1=D(7))
CLOSE = CallLevels(D(84), D(84), (D(90), D(110)), D(60))                 # D = 6
FAR = CallLevels(D(84), D(84), (D(94), D(114)), D(60))                   # D = 10
EARLY = T.replace(hour=9, minute=59, second=59)                          # T is 10:00:00, five days before expiry


def bought(rules=KEEP, levels=FAR, fill="84", at=EARLY, expiry=EXPIRY, underlying="NIFTY", move="2", cost="0.8"):
    t = TeacherTrade(levels, rules, at, expiry=expiry, underlying=underlying)
    t.state = BUYING
    t.bought(D(fill), at, D(cost))
    t.movement = lambda _: D(move)
    return t


def walk(t, bids):
    for i, b in enumerate(bids, 1):
        b = D(str(b))
        if any(a.kind == SELL for a in t.on_quote(Quote(t.entry_at + timedelta(seconds=i), b, b, b + D("0.10")))):
            return b
    return None


def test_a_close_first_target_is_kept_itself():
    for at in (EARLY, T.replace(hour=14)):                                # whatever the time of the buy
        t, before = bought(levels=CLOSE, at=at), bought(ON, levels=CLOSE, at=at)
        for x, new, old in (("88.80", "86.80", "86.80"), ("89.95", "87.95", "87.95"),       # before T1 as it was
                            ("90.05", "90", "88.50"), ("100", "90", "88.50"), ("110", "100", "100")):
            assert walk(t, [x]) is None and walk(before, [x]) is None
            assert (t.stop, before.stop) == (D(new), D(old)), x


def test_exactly_at_the_target_it_is_sold_there():
    t = bought(levels=CLOSE)
    assert walk(t, ["88.80", "90"]) == D(90) and t.end_reason == "crossed_on_raise"


def test_an_early_buy_keeps_85_percent():
    t, before, late = bought(), bought(ON), bought(at=T)
    for x, new, old in (("92", "88", "88"), ("93.95", "89.95", "89.95"), ("94", "92.50", "91.50"), ("104", "92.50", "91.50"),
                        ("114", "104", "104"), ("140", "112", "112")):    # (the middle of T1 and T2; then 14 movements)
        assert [walk(z, [x]) for z in (t, before, late)] == [None] * 3
        assert (t.stop, before.stop, late.stop) == (D(new), D(old), D(old)), x


@pytest.mark.parametrize("fill,at,share", [
    ("87.05", T, 1), ("87", T, None), ("87", EARLY, D("0.85")), ("84", EARLY, D("0.85")), ("84", T, None)])
def test_which_trades(fill, at, share):
    assert bought(fill=fill, at=at).kept == share


def test_never_on_the_expiry_day_and_only_nifty_with_the_roomier_lock():
    for levels in (CLOSE, FAR):
        assert bought(levels=levels, expiry=EARLY.date()).kept is None
        assert bought(levels=levels, expiry=EARLY.date() + timedelta(days=1)).kept is not None
        for rules in (ON, WATCH, replace(KEEP, nifty_room="off"), replace(KEEP, nifty_room="watch"), TradeRules(nifty_room="on", keep_t1=D(7))):
            assert bought(rules, levels=levels).kept is None
        assert bought(levels=levels, underlying="SENSEX").kept is None
        assert TeacherTrade(levels, KEEP, EARLY, expiry=EXPIRY, underlying="NIFTY").kept is None        # not bought yet


def test_the_time_is_indian_time_and_the_day_that_of_the_buy():
    from datetime import timezone
    assert bought(at=EARLY.astimezone(timezone.utc)).kept == D("0.85") and bought(at=T.astimezone(timezone.utc)).kept is None


def test_settings():
    env = lambda s, **kw: TradeRules.from_env({"TE_STRATEGY": s, **kw}.get)
    assert env(START_II).keep_t1 == env(START_III).keep_t1 == D(7)
    assert env(SENSEX_GUARDIAN).keep_t1 is env("pinnacle_g_stretch3").keep_t1 is env("gsafe_smarter").keep_t1 is TradeRules().keep_t1 is None
    assert env(START_II, TE_OTHER_DAYS_LOCK=" ").keep_t1 == env(SENSEX_GUARDIAN, TE_OTHER_DAYS_LOCK="on").keep_t1 == D(7)
    off = env(START_II, TE_OTHER_DAYS_LOCK="off")
    assert off.keep_t1 is None and off.close_t1 == D(7) and replace(env(START_II), keep_t1=None) == off      # nothing else changes
    with pytest.raises(ValueError):
        env(START_II, TE_OTHER_DAYS_LOCK="maybe")
    for bad in ({"keep_t1": D(0)}, {"keep_t1": D(7), "keep_early": D("0.7")}, {"keep_t1": D(7), "keep_early": D("1.01")}):
        with pytest.raises(ValueError):
            TradeRules(**bad)


def reference(fill, cost, targets, stop, move, early, today, close, bids):
    """Both rules of 30 December written again from their description: (index of the sale, stops)."""
    gap, floor, peak, stops = targets[0] - fill, fill + max(D(2), cost + D("0.05")), fill, []
    second = targets[1] if len(targets) > 1 else targets[0] + gap
    share = D("0.75") if today else D(1) if gap < 7 else D("0.85") if early else D("0.75")
    for i, b in enumerate(bids):
        if b <= stop:
            return i, stops
        peak = max(peak, b)
        if peak >= fill + gap * D("0.8") and peak > floor:
            least = max(gap / 10, D("1.5"))
            if peak < targets[0]:
                level = peak - (D(2) if gap < 10 else D(4) if gap <= 20 else max(least, D(4)))
            else:
                behind = max(least, 14 * move)
                if close and gap < 7 and peak < fill + 20:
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


@pytest.mark.parametrize("seed", range(40))
def test_random_paths_match_the_description_across_restarts(seed):
    rnd, seen_shares = random.Random(5000 + seed), set()
    for _ in range(25):
        entry, d = D(rnd.randrange(20, 250)), D(rnd.choice([3, 4, 5, 6, 7, 8, 10, 15, 25]))
        targets = tuple(entry + n * d for n in range(1, rnd.choice([2, 3, 4])))
        lv = CallLevels(entry, entry, targets, (entry * D("0.6")).quantize(D(1)))
        early, today, close = rnd.random() < .5, rnd.random() < .3, rnd.random() < .5
        at, rules = EARLY if early else T, replace(KEEP, close_t1=D(7) if close else None)
        kw = dict(expiry=at.date() if today else EXPIRY, underlying="NIFTY")
        fill = min(entry + D(rnd.randrange(0, int(d * 10))) / 20, TeacherTrade(lv, rules, at, **kw).band_high)
        cost, move = D(rnd.randrange(5, 150)) / 100, D(rnd.randrange(1, 40)) / 20
        x, bids = fill, []
        for _ in range(rnd.randrange(20, 160)):
            x = max(D("0.05"), x + D(rnd.randrange(-22, 30)) / 20 * (1 + d / 15))
            bids.append(to_tick(x, D("0.05")))
        t = bought(rules, lv, fill, at, kw["expiry"], move=move, cost=cost)
        seen_shares.add(t.kept)
        want, got, stops = reference(fill, cost, targets, t.stop, move, early, today, close, bids), None, []
        for i, b in enumerate(bids):
            before = t.stop
            if any(a.kind == SELL for a in t.on_quote(Quote(at + timedelta(seconds=i), b, b, b + D("0.10")))):
                got = i
                break
            assert t.stop >= before
            stops.append(t.stop)
            if rnd.random() < .2:
                snap, known = json.loads(json.dumps(t.snapshot())), t.move is not None
                t = TeacherTrade(lv, rules, at, **kw)
                t.restore(snap)
                t.movement = (lambda _: D(99)) if known else (lambda _: move)
        assert (got, stops) == want
    assert None in seen_shares and len(seen_shares) >= 2


@pytest.mark.parametrize("seed", range(20))
def test_expiry_days_and_late_far_buys_trade_exactly_as_before(seed):
    rnd = random.Random(seed)
    new = replace(KEEP, close_t1=D(7))
    for levels, at, expiry in ((CLOSE, EARLY, EARLY.date()), (FAR, EARLY, EARLY.date()), (FAR, T, EXPIRY)):
        a, b, x = (bought(r, levels, at=at, expiry=expiry, move="0.6") for r in (new, replace(new, keep_t1=None))), None, 84.0
        a, b = a
        for i in range(400):
            x = max(40.0, x + rnd.choice([-1.5, -.6, -.2, .25, .7, 1.6]))
            p = to_tick(D(str(round(x, 2))), D("0.05"))
            q = Quote(at + timedelta(seconds=i), p, p, p + D("0.10"))
            assert a.on_quote(q) == b.on_quote(q) and a.stop == b.stop
            if a.state != OPEN:
                break


# ------------------------------------------------------------------------------------------- in the trader
def test_what_the_twin_follows():
    twin = lambda kind, rules: Twin(kind, CLOSE, rules, T, expiry=EXPIRY, movement=lambda at: D(1)).trade.rules
    both = replace(KEEP, close_t1=D(7))
    assert (twin(WIDE, both).close_t1, twin(WIDE, both).keep_t1, twin(WIDE, both).nifty_room) == (None, None, "on")
    assert twin(T1, both) == replace(both, nifty_room="off") and twin(ROOM, replace(both, nifty_room="watch")) == both


@pytest.mark.parametrize("real", [False, True])
def test_it_sells_at_the_target_and_the_wide_lock_is_followed_beside_it(tmp_path, real):
    fake = SlowKite() if real else None
    w = world(tmp_path, fake, rules=replace(KEEP, min_room=D(1)))

    async def go():
        live = await start(w)
        t = live.trade
        assert t.entry_at.astimezone(IST).date() < live.contract.expiry
        live.levels = t.levels = CallLevels(live.levels.entry_low, live.levels.entry_high, (t.entry + 5, t.entry + 30), live.levels.stop)
        live.room, e = None, float(t.entry)                               # begun again with this close target
        live.moves.value = t.movement = lambda at: D(1)
        for up in (4, 5.5, 9, 9):                                         # (the lock beside is saved every 5 s at most)
            await bid(w, round(e + up, 2), secs=6)
        assert live.room.kind == WIDE and t.stop == t.entry + 5 and live.room.trade.stop == t.entry + D("3.75")
        restart(w, fake)
        live = w.live()
        live.needs_recovery = False
        assert live.trade.stop == t.entry + 5 and live.room.kind == WIDE and live.room.trade.rules.keep_t1 is None
        await bid(w, round(e + 4.9, 2))
        assert live.held == 0 and live.room.running
        await bid(w, round(e + 3.5, 2))
        assert not live.room.running and row(w)["kind"] == WIDE
        text = w.trader.report_text(w.now.date())
        assert "the new lock made" in text and "New NIFTY lock against the wide one, before charges:" in text
    run(go())


# ------------------------------------------------------------------------------------------- the evening check
def said(strategy=START_II, **setting):
    """The real start message."""
    class Said(Exception):
        pass

    async def say(text):
        raise Said(text)
    from types import SimpleNamespace as NS
    app = object.__new__(tr.Runtime)
    app.rules, app.s, app.partner_says = TradeRules.from_env({"TE_STRATEGY": strategy, **setting}.get), NS(mode="real", read_all=True), ""
    app.ensure_bot = lambda: None
    app.trader = NS(rules=app.rules, day=DAY, ensure_day=lambda day: None, say=say)
    with pytest.raises(Said) as x:
        asyncio.run(app.run())
    return str(x.value)


@pytest.mark.parametrize("setting,close,keep", [
    ({}, True, True), ({"TE_OTHER_DAYS_LOCK": "off"}, True, False), ({"TE_CLOSE_T1_LOCK": "off"}, False, True), ({"TE_NIFTY_ROOM": "off"}, False, False)])
def test_the_start_message_tells_the_evening_check(tmp_path, setting, close, keep):
    text = said(**setting)
    assert ("Not on expiry day: T1 itself is kept when it is under 7 points away, else 85% of the way for a buy before 10:00." in text) is keep
    d = dc.load_day(DAY, *ledgers(tmp_path, posts=(), extra=[("08:50:00", text)]), CH)
    assert (d.close_t1, d.keep_t1) == (close, keep)
    for other in ({}, {"TE_OTHER_DAYS_LOCK": "off"}, {"TE_OTHER_DAYS_LOCK": "on"}):
        assert (dc.day_rules(d, other.get).keep_t1 is not None) is keep, "the day decides, not today's setting"


def test_a_day_before_the_release_is_replayed_without_it(tmp_path):
    before = said(TE_OTHER_DAYS_LOCK="off")
    d = dc.load_day(DAY, *ledgers(tmp_path, posts=(), extra=[("08:50:00", before), ("19:30:00", said())]), CH)
    assert d.keep_t1 is False and d.close_t1 is True
    assert dc.day_rules(replace(d, keep_t1=None), {}.get).keep_t1 == 7


@pytest.mark.parametrize("real", [START_II, START_III])
def test_the_strategy_beside_has_it_and_the_old_lock_does_not(tmp_path, quiet, real):  # noqa: F811
    reader, trader = ledgers(tmp_path, posts=((1, "new", CALL_CLOSE, None),), trade=False, extra=[("08:50:00", said(real))])
    d = dc.load_day(DAY, reader, trader, CH)
    d.cash = D(30000)
    seen, good = [], dc.replay

    async def look(day, *a, **k):
        seen.append((day.strategy, day.close_t1, day.keep_t1))
        return await good(day, *a, **k)
    dc.replay = look
    try:
        folder = write_archive(tmp_path / "ticks", a_day([98, 102, 104, 101, 100, 99, 90, *BACK[:0]]))
        res = dc.check_day(d, folder)
    finally:
        dc.replay = good
    assert (dc.BESIDE[real], True, True) in seen and (real, False, False) in seen and (real, True, True) in seen
    new, (old,), (other,) = res["rows"][0]["replay"], res["old_lock"]["trades"], res["beside"]["trades"]
    assert res["trouble"] == [] and new["sell"] == other["sell"] and D(new["sell"]) > D(old["sell"])
    assert f"{dc.NAMES[real]}_Old_Lock on paper" in dc.message(res, [])


def test_the_old_lock_runs_also_when_only_this_rule_was_on(tmp_path, quiet):  # noqa: F811
    d = dc.load_day(DAY, *ledgers(tmp_path, posts=((1, "new", CALL_CLOSE, None),), trade=False, extra=[("08:50:00", said(TE_CLOSE_T1_LOCK="off"))]), CH)
    folder = write_archive(tmp_path / "ticks", a_day(BACK))
    assert "old_lock" in dc.check_day(d, folder)
    d.keep_t1 = False
    assert "old_lock" in dc.check_day(d, folder), "the start at 70% alone is a new lock too"
    d.lock_at = "0.8"
    assert "old_lock" not in dc.check_day(d, folder)
