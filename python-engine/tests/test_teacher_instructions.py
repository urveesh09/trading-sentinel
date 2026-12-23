"""The teacher's instructions: merged targets, corrected options, fresh calls, and the full day's report."""
import asyncio
import json
import random
from datetime import date, timedelta
from decimal import Decimal as D

import pytest

import teacher_observer as to
import teacher_trader as tr
import teacher_userclient as reader
import teacher_telegram as tt
from teacher_parser import ContractRef, corrected_contract, parse_message
from teacher_trade import (BUYING, CANCELLED, CLOSED, OPEN, WAITING, CallLevels, TeacherBook, TradeRules)
from tests.test_teacher_trader import (CH, EXP, LOT, OWNER_ID, SMARTER, SYM, SYM2, T0, TOKEN, TOKEN2, FakeKite,
                                       World, _kb, run, smart_world)

DAY = date(2026, 12, 21)
CALL = "BUY NIFTY 26000 CE 22 DEC @95 TARGET 110/130 SL 80"
FRESH = "BUY FRESH NIFTY 26000 CE 22 DEC @105 TARGET 120/140 SL 90"
FIX = "This trade is 26100 CE"


# ============================================================================= merged later targets
def targets(text, entry="@20/25", sl="7", repair=True):
    p = parse_message(f"Buy Nifty 25300 pe {entry}\n\nTarget {text}\nSl {sl}", DAY, repair_targets=repair)
    return [str(t) for t in p.targets], [r for r in p.reasons if r != "expiry_missing"], p


def test_the_22_december_typo_is_read_only_when_enabled():
    assert targets("33,4060+", repair=False)[:2] == (["33", "4060"], ["target_implausible"])
    got, why, p = targets("33,4060+")
    assert (got, why) == (["33", "40", "60"], []) and p.targets_open == (False, False, True)
    assert p.targets_posted == (D(33), D(4060)) and p.to_dict()["targets_posted"] == ["33", "4060"]
    assert "targets_posted" not in targets("33,40,60+")[2].to_dict()


@pytest.mark.parametrize("text,entry,sl,want", [
    ("110,125140+", "@100", "84", ["110", "125", "140"]),
    ("33,405060+", "@20/25", "7", ["33", "40", "50", "60"]),
    ("33,4060,80+", "@20/25", "7", ["33", "40", "60", "80"]),
    ("33,4060+\n7", "@20/25", None, ["33", "40", "60"]),         # the stop is a bare last line
])
def test_other_merged_later_targets(text, entry, sl, want):
    body = f"Buy Nifty 25300 pe {entry}\n\nTarget {text}" + (f"\nSl {sl}" if sl else "")
    p = parse_message(body, DAY, repair_targets=True)
    assert [str(t) for t in p.targets] == want and set(p.reasons) <= {"expiry_missing"}


@pytest.mark.parametrize("text,entry", [
    ("110127+", "@100"),             # 14 Dec: the FIRST target is merged: never repaired
    ("3340,60", "@20/25"),           # first target merged
    ("33,4060,5080", "@20/25"),      # two merged numbers
    ("33,40600", "@20/25"),          # 40|600 is over the limit: no reading
    ("33,4060.5", "@20/25"),         # decimals
    ("33,3020", "@20/25"),           # falling
    ("T1 33 T2 4060", "@20/25"),     # labelled targets
    ("20,4060", "@20/25"),           # T1 not above the entry
    ("3,102030405", "@1/2"),         # several readings, or none: held either way
])
def test_unsafe_target_typos_stay_held(text, entry):
    assert targets(text, entry)[1:2] != ([],)
    a, b = targets(text, entry), targets(text, entry, repair=False)
    assert a[0] == b[0] and a[1] == b[1]


def test_a_merged_target_never_has_two_readings():
    """Every target is above the entry and at most ten times it, so taking one more digit into a part
    always overshoots: a merged number has one reading or none. Checked over every number to 60,000."""
    from teacher_parser import _split_merged
    fixed = 0
    for n in range(51, 60000):
        raw = str(n)
        cuts = [(int(raw[:i]), int(raw[i:])) for i in range(1, len(raw)) if raw[i] != "0"]
        cuts += [(int(raw[:i]), int(raw[i:j]), int(raw[j:])) for i in range(1, len(raw))
                 for j in range(i + 1, len(raw)) if raw[i] != "0" and raw[j] != "0"]
        fits = [x for x in cuts if x[0] > 6 and x[-1] <= 50 and all(a < b for a, b in zip(x, x[1:]))]
        got = _split_merged((D(6), D(n)), D(5))
        assert len(fits) <= 1 and (got[1] if got else None) == (tuple(map(D, fits[0])) if fits else None)
        fixed += bool(fits)
    assert fixed > 1000


def test_repair_changes_nothing_that_was_already_read():
    for text in (CALL, FRESH, "Buy Nifty 25450 pe @55/60\n\nTarget 70,80,95+\nSl 40", "95😞", "ALL TARGET DONE",
                 "Buy Nifty 25750 pe @90\nTarget 100,113+\n75", "Buy Sensex 83400 pe @300 Target 320,350,380++ Sl 260"):
        assert parse_message(text, DAY) == parse_message(text, DAY, repair_targets=True)


def test_reader_admits_the_repaired_call_and_says_so(tmp_path, monkeypatch):
    text = "Buy Nifty 26000 ce @20/25\n\nTarget 33,4060+\nSl 7"
    for on in (False, True):
        obs = to.TeacherObserver(":memory:", to.TeacherPolicy(channel_id=CH, repair_targets=on))
        out = obs.process(to.ChannelEvent(CH, 1, "new", T0, T0, text))
        assert out.decision == (to.ENTRY_CANDIDATE if on else to.HOLD)
        assert ("Targets posted as 33, 4060" in tt.describe(out)) is on
        same = obs.process(to.ChannelEvent(CH, 1, "edit", T0, T0, text, revision=5))
        assert same.reasons == ("edit_no_change",)
        obs.close()


# ============================================================================= which option a reply names
@pytest.mark.parametrize("text,want", [
    ("This trade is 25350 PE", (25350, "PE")),       # 22 Dec
    ("25400 CE", (25400, "CE")),                     # 4 Dec: the side was wrong
    ("Not 25400 PE, 25350 PE", (25350, "PE")),
    ("Nifty 25350 pe", (25350, "PE")),
    ("Sorry strike 25400 wrong it is 25350 PE", (25350, "PE")),
    ("25400 PE", None),                              # its own option
    ("25350 PE 40🔥", None),                         # a price: progress on another option
    ("25350 PE done", None),
    ("Exit 25350 PE", None), ("Avoid 25350 PE", None), ("Sl 5 25350 PE", None), ("Hold 25350 PE", None),
    ("Buy 25350 PE @15 Target 20 Sl 7", None),       # a call of its own
    ("25350 PE or 25300 PE", None),                  # two options
    ("Sensex 84000 PE", None), ("25333 PE", None), ("25350", None), ("🔥", None), ("", None),
])
def test_only_a_bare_option_corrects_a_call(text, want):
    got = corrected_contract(text, "NIFTY", 25400, "PE")
    assert got == (ContractRef("NIFTY", *want) if want else None)


def test_reader_records_a_correction_only_for_a_direct_reply_to_a_live_call_of_today():
    obs = to.TeacherObserver(":memory:", to.TeacherPolicy(channel_id=CH))

    def post(mid, text, reply=None, kind="new", at=T0, rev=0):
        return obs.process(to.ChannelEvent(CH, mid, kind, at, at, text, reply_to=reply, revision=rev))
    call = post(1, CALL).call_id
    r = post(2, FIX, reply=1)
    assert (r.decision, r.reasons, r.call_id, r.action_created) == (to.HOLD, (to.CORRECTION,), call, False)
    assert "names 26100 CE" in tt.describe(r)
    assert obs.call(call)["strike"] == 26000 and obs.call(call)["revision"] == 1    # the call itself is untouched
    assert to.CORRECTION not in post(3, FIX).reasons                                # not a reply
    assert to.CORRECTION not in post(4, FIX, reply=2).reasons                       # a reply to the reply
    assert to.CORRECTION not in post(5, FIX, reply=1, at=T0 + timedelta(days=1)).reasons
    post(1, "", kind="delete")
    assert to.CORRECTION not in post(6, FIX, reply=1).reasons


# ============================================================================= helpers for the trader
def world(tmp_path, **kw):
    kw = {"corrections": True, "fresh_replace": True, "delete_cancels": True, **kw}
    w = smart_world(tmp_path, oi=0, **kw)
    return w


def press(w, label, uid=OWNER_ID):
    return w.trader.on_press(w.button(label), "Owner", uid)


def restart(w, broker=None):
    w.trader = w.make(broker)
    w.trader.oi_signal = lambda live, at: 0
    w.trader.ensure_day(w.now.date())
    return w.trader


def buys(w):
    return {lv.contract.strike: lv.bought_qty for lv in w.trader.live.values() if lv.bought_qty}


# ============================================================================= corrections
def test_correction_pauses_then_the_owner_moves_the_call(tmp_path):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        w.post(2, FIX, reply_to=1, delay=600)
        await w.poll()
        assert w.live().paused and "buying is paused" in w.texts()[-1]
        await w.tick(97, bid=96.5, ask=97)                   # a buyable price of the old option
        await w.tick(97, bid=96.5, ask=97, token=TOKEN2)     # and of the new one: nothing yet
        assert buys(w) == {}
        assert "chose NIFTY 26100 CE" in await press(w, "Use 26100 CE")
        old, new = w.live(), w.trader.live[f"{CH}:1/c"]
        assert (old.trade.state, old.trade.end_reason, new.trade.state) == (CANCELLED, "contract_corrected", WAITING)
        assert new.received_at == old.received_at            # the entry hour is not extended
        assert TOKEN2 in w.feed.tokens and TOKEN not in w.feed.tokens
        await w.tick(97, bid=96.5, ask=97)
        assert buys(w) == {}
        await w.tick(97, bid=96.5, ask=97, token=TOKEN2)
        assert buys(w) == {26100: LOT}
        assert await press(w, "Use 26100 CE") == "This question is closed."
        w.post(3, "Exit", reply_to=1)                        # replies to the post follow the corrected trade
        await w.poll()
        assert "Exit NIFTY 26100 CE" in w.texts()[-1]
        assert "closed" not in await press(w, "Exit now")
        assert new.trade.state == CLOSED
    run(go())


@pytest.mark.parametrize("label,reason", [("Keep 26000 CE", None), ("Drop both", "dropped_by_owner")])
def test_correction_kept_or_dropped(tmp_path, label, reason):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        w.post(2, FIX, reply_to=1)
        await w.poll()
        await press(w, label)
        await w.tick(97, bid=96.5, ask=97)
        assert buys(w) == ({} if reason else {26000: LOT}) and w.live().trade.end_reason == reason
        n = len(w.bot.sent)
        w.obs.process(to.ChannelEvent(CH, 1, "edit", w.now, w.now, CALL.replace("26000", "26100"), revision=9))
        await w.poll()                                       # the same option again, by an edit: already answered
        assert not any(b for _, b in w.bot.sent[n:])
    run(go())


def test_no_answer_buys_nothing_and_ends_with_the_original_hour(tmp_path):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        w.post(2, FIX, reply_to=1, delay=1800)
        await w.poll()
        for _ in range(8):
            await w.clock(240)
            await w.tick(97, bid=96.5, ask=97)
            await w.tick(97, bid=96.5, ask=97, token=TOKEN2)
        assert w.live().trade.end_reason == "entry_wait_over" and len(w.trader.live) == 1
        assert await press(w, "Use 26100 CE") == "This question is closed." and buys(w) == {}
    run(go())


@pytest.mark.parametrize("answer", ["Use 26100 CE", "Keep 26000 CE"])
@pytest.mark.parametrize("hit", [TOKEN, TOKEN2])
def test_a_stop_touched_while_paused_ends_that_option(tmp_path, answer, hit):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        w.post(2, FIX, reply_to=1)
        await w.poll()
        await w.tick(79, bid=78.5, ask=79, token=hit)
        restart(w)                                           # the touch is remembered
        await w.clock(1)
        await press(w, answer)
        token = TOKEN2 if answer.startswith("Use") else TOKEN
        await w.tick(97, bid=96.5, ask=97, token=token)
        assert bool(buys(w)) is (hit != token)
        assert all(lv.trade.state in (OPEN, CANCELLED) for lv in w.trader.live.values())
    run(go())


def test_a_restart_keeps_the_pause_and_asks_again(tmp_path):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        w.post(2, FIX, reply_to=1)
        await w.poll()
        stale = w.button("Use 26100 CE")
        restart(w)
        assert w.live().paused
        await w.tick(97, bid=96.5, ask=97)
        assert buys(w) == {}
        assert await w.trader.on_press(stale, "Owner", OWNER_ID) == "This question is closed."
        await w.clock(1)                                     # asked again, new buttons
        assert w.button("Use 26100 CE") != stale
        n = len(w.bot.sent)
        await w.clock(31)
        assert len(w.bot.sent) == n                          # once is enough while it is open
        await press(w, "Use 26100 CE")
        restart(w)                                           # and the switch itself survives
        assert [lv.trade.state for lv in w.trader.live.values()] == [CANCELLED, WAITING]
        await w.tick(97, bid=96.5, ask=97, token=TOKEN2)
        assert buys(w) == {26100: LOT}
    run(go())


def test_an_undelivered_question_is_asked_again(tmp_path, monkeypatch):
    w = world(tmp_path)
    clock = [1000.0]
    monkeypatch.setattr(tr._time, "monotonic", lambda: clock[0])
    w.post(1, CALL)

    async def go():
        await w.poll()
        send, w.bot.send = w.bot.send, None

        async def lost(text, buttons=None):
            return None
        w.bot.send = lost
        w.post(2, FIX, reply_to=1)
        await w.poll()
        assert w.live().paused and not w.trader.fix_asks
        w.bot.send = send
        await w.clock(5)
        assert not w.trader.fix_asks
        clock[0] += 31
        await w.clock(5)
        assert len(w.trader.fix_asks) == 1
    run(go())


def test_a_bought_call_is_never_switched(tmp_path):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        await w.tick(97, bid=96.5, ask=97)
        w.post(2, FIX, reply_to=1)
        await w.poll()
        assert "already bought" in w.texts()[-1] and w.live().trade.state == OPEN and len(w.trader.live) == 1
        await w.clock(901)                                   # no answer: kept
        assert w.live().trade.state == OPEN
    run(go())


def test_a_correction_during_the_buy_waits_for_it(tmp_path):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        gate, real = asyncio.Event(), w.trader.broker.funds

        async def slow(c=None):
            await gate.wait()
            return await real(c)
        w.trader.broker.funds = slow
        buy = asyncio.create_task(w.tick(97, bid=96.5, ask=97))
        await asyncio.sleep(0)
        assert w.live().trade.state == BUYING
        w.post(2, FIX, reply_to=1)
        fix = asyncio.create_task(w.poll())
        await asyncio.sleep(0)
        gate.set()
        await buy
        await fix
        assert w.live().trade.state == OPEN and "already bought" in w.texts()[-1] and buys(w) == {26000: LOT}
    run(go())


def test_after_a_tried_order_a_correction_only_ends_the_call(tmp_path):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        w.live().buy_attempts = 1
        w.post(2, FIX, reply_to=1)
        await w.poll()
        assert "an order was already tried" in await press(w, "Use 26100 CE")
        assert w.live().trade.state == CANCELLED and len(w.trader.live) == 1
    run(go())


def test_correction_to_an_option_already_traded_is_refused(tmp_path):
    w = world(tmp_path)
    w.post(1, CALL)
    w.post(2, CALL.replace("26000", "26100"))

    async def go():
        await w.poll()
        w.post(3, FIX, reply_to=1)
        await w.poll()
        assert "already in this option" in await press(w, "Use 26100 CE")
        assert [lv.trade.state for lv in w.trader.live.values()] == [CANCELLED, WAITING]
    run(go())


def test_an_edit_that_changes_the_option_asks_and_uses_the_edited_levels(tmp_path):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        w.now += timedelta(seconds=30)
        w.obs.process(to.ChannelEvent(CH, 1, "edit", w.now, w.now,
                                      "BUY NIFTY 26100 CE 22 DEC @90 TARGET 105/120 SL 75", revision=5))
        await w.poll()
        await press(w, "Use 26100 CE")
        new = w.trader.live[f"{CH}:1/c"]
        assert (new.levels.entry_low, new.levels.targets[0], new.levels.stop) == (D(90), D(105), D(75))
        # a later edit of the levels alone, still showing the first option, does not move it back
        w.obs.process(to.ChannelEvent(CH, 1, "edit", w.now, w.now, CALL.replace("80", "82"), revision=6))
        await w.poll()
        assert not w.trader.fix_asks and new.trade.state == WAITING
    run(go())


@pytest.mark.parametrize("uid", [None, 999])
def test_only_an_owner_may_answer(tmp_path, uid):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        w.post(2, FIX, reply_to=1)
        await w.poll()
        assert "Not allowed" in await press(w, "Use 26100 CE", uid)
        assert w.live().paused
    run(go())
    w = world(tmp_path / "b", owner_ids=frozenset())         # no owners set: nobody can move a call
    w.post(1, CALL)
    run(go())


def test_off_means_the_old_behaviour(tmp_path):
    w = world(tmp_path, corrections=False, fresh_replace=False)
    w.post(1, CALL)
    w.post(2, FIX, reply_to=1)
    w.post(3, FRESH)

    async def go():
        await w.poll()
        assert w.live().fix is None and len(w.trader.live) == 1
        assert not any(b for _, b in w.bot.sent) and "still active" in w.texts()[-1]
        await w.tick(97, bid=96.5, ask=97)
        assert buys(w) == {26000: LOT}
    run(go())


# ============================================================================= fresh calls
def test_fresh_call_takes_an_untouched_watch(tmp_path):
    w = world(tmp_path, wallet=D(25000))
    w.post(1, CALL)
    w.post(2, CALL.replace("26000", "26100"))                # the other slot is full too

    async def go():
        await w.poll()
        await w.tick(108, bid=107.5, ask=108)                # above the old call's 102.50 cap
        w.now += timedelta(seconds=700)
        w.post(3, FRESH)
        await w.poll()
        old, new = w.live(1), w.live(3)
        assert (old.trade.state, old.trade.end_reason, new.trade.state) == (CANCELLED, "replaced_by_fresh_call",
                                                                            WAITING)
        assert "Fresh call (replaces the 10:00 call @95, never bought)" in w.texts()[-1]
        assert new.received_at > old.received_at and TOKEN in w.feed.tokens
        await w.poll()
        await w.tick(108, bid=107.5, ask=108)
        assert buys(w) == {26000: LOT} and new.trade.entry == D(108)
        assert sum(lv.trade.state in tr.ACTIVE for lv in w.trader.live.values()) == 2
    run(go())


@pytest.mark.parametrize("second,why", [
    (CALL.replace("BUY", "BUY FRESH"), "same levels"),
    (FRESH.replace("FRESH ", ""), "not said to be fresh"),
    (FRESH.replace("FRESH", "AGAIN"), "again is not fresh"),
    (FRESH.replace("120/140", "106/140").replace("SL 90", "SL 104"), "no room to buy"),
])
def test_other_repeats_leave_the_waiting_call_alone(tmp_path, second, why):
    w = world(tmp_path)
    w.post(1, CALL)
    w.post(2, second)

    async def go():
        await w.poll()
        assert w.live().trade.state == WAITING and f"{CH}:2" not in w.trader.live, why
        assert "26000 CE @95, waiting" in w.texts()[-1]
    run(go())


@pytest.mark.parametrize("touch", ["bought", "attempt", "recovery", "exit", "loss_limit", "late"])
def test_fresh_call_never_replaces_a_touched_one(tmp_path, touch):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        live = w.live()
        if touch == "bought":
            await w.tick(97, bid=96.5, ask=97)
        elif touch == "attempt":
            live.buy_attempts = 1
        elif touch == "recovery":
            live.needs_recovery = True
        elif touch == "exit":
            live.retry_exit = "owner_exit"
        elif touch == "loss_limit":
            w.trader.book.halt()
        w.post(2, FRESH)
        if touch == "late":
            w.now += timedelta(seconds=90)
        await w.poll()
        assert live.trade.state in (WAITING, OPEN) and f"{CH}:2" not in w.trader.live
    run(go())


def test_fresh_call_waits_for_a_buy_under_way(tmp_path):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        lock = w.live().lock
        await lock.acquire()
        w.post(2, FRESH)
        task = asyncio.create_task(w.poll())
        for _ in range(5):
            await asyncio.sleep(0)
        w.live().buy_attempts = 1                            # an order went out while it held the lock
        lock.release()
        await task
        assert w.live().trade.state == WAITING and f"{CH}:2" not in w.trader.live
    run(go())


def test_real_mode_unclear_order_blocks_a_replacement(tmp_path):
    fake = FakeKite()
    w = World(tmp_path, mode="real", broker=_kb(fake), rules=SMARTER, fresh_replace=True)
    w.trader.oi_signal = lambda live, at: 0
    w.post(1, CALL)

    async def go():
        await w.poll()
        w.trader.broker.pending.add("TEX", "B", LOT, SYM)
        w.post(2, FRESH)
        await w.poll()
        assert w.live().trade.state == WAITING and f"{CH}:2" not in w.trader.live
        w.trader.broker.pending.resolve("TEX", "test")
        w.post(3, FRESH)
        await w.poll()
        assert w.live().trade.state == CANCELLED and w.live(3).trade.state == WAITING
        await w.tick(108, bid=107.5, ask=108)
        assert w.live(3).held == LOT and w.live(3).stop_order    # bought and protected at Zerodha
        assert sum(o["transaction_type"] == "BUY" for o in fake.orders_.values()) == 1
    run(go())


def test_a_fresh_call_also_ends_an_open_correction(tmp_path):
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        w.post(2, FIX, reply_to=1)
        w.post(3, FRESH)
        await w.poll()
        assert w.live(3).trade.state == WAITING and not w.live(3).paused
        assert await press(w, "Use 26100 CE") == "This question is closed."
        assert len(w.trader.live) == 2
    run(go())


@pytest.mark.parametrize("how", ["fresh", "fix"])
def test_a_crash_while_saving_the_change_leaves_one_watch(tmp_path, how):
    """The two trades are one write: after a crash there is the old watch or the new, never both."""
    w = world(tmp_path)
    w.post(1, CALL)

    async def go():
        await w.poll()
        w.post(2, FRESH) if how == "fresh" else w.post(2, FIX, reply_to=1)
        real = w.store._write

        def broken(mode, live):
            if live.call_id != f"{CH}:1":
                raise RuntimeError("power cut")
            real(mode, live)
        if how == "fix":
            await w.poll()
        w.store._write = broken
        if how == "fresh":
            before = w.store.get("last_event")
            await w.poll()
            w.store.put("last_event", before)                # it never got to mark the event done
        else:
            with pytest.raises(RuntimeError):
                await press(w, "Use 26100 CE")
        w.store._write = real
        restart(w)
        assert [(lv.call_id, lv.trade.state) for lv in w.trader.live.values()] == [(f"{CH}:1", WAITING)]
        if how == "fresh":
            await w.poll()
            assert w.live().trade.state == CANCELLED and w.live(2).trade.state == WAITING
        else:
            assert w.live().paused
        restart(w)
        assert sum(lv.trade.state in tr.ACTIVE for lv in w.trader.live.values()) == 1
    run(go())


def test_book_replace_is_all_or_nothing():
    book, lv = TeacherBook(TradeRules(max_open=2)), CallLevels(D(95), D(95), (D(110),), D(80))
    for k, c in (("a", "A"), ("b", "B")):
        book.admit(k, c, lv, T0, expiry=EXP)

    def rep(old, key, c, levels=lv):
        return book.replace(old, key, c, levels, T0, expiry=EXP, reason="r")
    assert rep("a", "b", "C")[1] == "already_traded" and rep("a", "n", "B")[1] == "already_in_this_option"
    assert rep("zz", "n", "C")[1] == "not_waiting"
    assert rep("a", "n", "C", CallLevels(D(95), D(95), (D(96),), D(94)))[1] == "no_room_to_buy"
    assert book.trades["a"][1].state == WAITING and "n" not in book.trades
    trade, why = rep("a", "n", "A")
    assert why is None and trade.state == WAITING and book.trades["a"][1].state == CANCELLED
    assert rep("a", "m", "A")[1] == "not_waiting" and book.admit("x", "X", lv, T0, expiry=EXP)[1] == "max_open_trades"
    book.halt()
    assert rep("n", "m", "A")[1] == "day_loss_limit" and trade.state == WAITING


# ============================================================================= random days
@pytest.mark.parametrize("seed", range(60))
def test_random_instruction_days(tmp_path, seed):
    """Calls, fresh calls, corrections, edits, deletions, presses, prices, restarts in any order: never two
    live trades on one option, never more than two in all, never a buy while paused, one buy per call,
    and the report accounts for every call."""
    rng = random.Random(seed)
    w = world(tmp_path, wallet=D(100000))
    mids, calls, paused_buys = 0, [], []

    def guard():
        real = w.trader.broker.buy

        async def buy(c, qty, limit, q, call_id, attempt):
            live = w.trader.live[call_id]
            if live.fix is not None and live.fix["status"] == "open":
                paused_buys.append(call_id)
            assert live.contract == c
            return await real(c, qty, limit, q, call_id, attempt)
        w.trader.broker.buy = buy

    async def go():
        nonlocal mids
        guard()
        for _ in range(70):
            act = rng.random()
            strike = rng.choice([26000, 26100, 26200])
            if act < .16:
                mids += 1
                entry = rng.choice([90, 95, 105])
                w.post(mids, f"BUY {rng.choice(['', 'FRESH ', 'AGAIN '])}NIFTY {strike} CE 22 DEC @{entry} "
                             f"TARGET {entry + 15}/{entry + 35} SL {entry - 15}", delay=rng.choice([1, 1, 40]))
                calls.append(mids)
            elif act < .28 and calls:
                mids += 1
                w.post(mids, rng.choice([f"This trade is {strike} CE", f"{strike} CE", "Exit", "Avoid", "95😞"]),
                       reply_to=rng.choice(calls))
            elif act < .32 and calls:
                m = rng.choice(calls)
                w.obs.process(to.ChannelEvent(CH, m, "edit", w.now, w.now,
                                              f"BUY NIFTY {strike} CE 22 DEC @95 TARGET 110/130 SL 80",
                                              revision=int(w.now.timestamp())))
            elif act < .34 and calls:
                w.obs.process(to.ChannelEvent(CH, rng.choice(calls), "delete", w.now, w.now))
            elif act < .46:
                asks = [b for _, b in w.bot.sent if b]
                if asks:
                    await w.trader.on_press(rng.choice(rng.choice(asks[-3:]))[1], "Owner", OWNER_ID)
            elif act < .52:
                restart(w)
                guard()
            elif act < .60:
                await w.clock(rng.choice([1, 30, 400]))
            else:
                px = rng.choice([70, 88, 96, 101, 107, 112, 125])
                await w.tick(px, bid=px - .5, ask=px, token=TOKEN + strike - 26000)
            await w.poll()
            active = [lv for lv in w.trader.live.values() if lv.trade.state in tr.ACTIVE]
            assert len(active) <= 2 and len({lv.contract.token for lv in active}) == len(active)
            assert all(lv.buy_orders <= 1 for lv in w.trader.live.values())
            for lv in w.trader.live.values():               # memory and disk agree
                row = w.store.db.execute("SELECT snap FROM tt_trades WHERE call_id=?", (lv.call_id,)).fetchone()
                assert json.loads(row["snap"])["state"] == lv.trade.state
        assert not paused_buys
        text = w.trader.report_text(DAY)
        n = len(w.ledger.day_calls(DAY))
        head = next(x for x in text.split("\n") if x.startswith("Calls posted")) if n else ""
        if n:
            nums = [int(x) for x in head.replace(".", "").replace(",", "").split() if x.isdigit()]
            assert nums[0] == n == sum(nums[1:]) and n == len(set(calls))
            assert "the trader never saw it" not in text
    run(go())


# ============================================================================= the day's report
def test_report_accounts_for_every_call(tmp_path):
    w = world(tmp_path)

    async def go():
        w.post(1, CALL)
        w.post(2, FRESH.replace("FRESH ", ""))                                    # blocked by 1
        w.post(3, "Buy Nifty 26200 ce @20/25\nTarget 33,4060+\nSl 7")             # the reader holds it
        w.post(4, "Buy fresh near 20 and make money")                             # chatter: not a call
        w.post(5, "95😞")
        await w.poll()
        await w.tick(97, bid=96.5, ask=97)
        await w.tick(79, bid=78.5, ask=79)
        w.post(6, CALL.replace("26000", "26100"))
        w.post(7, CALL.replace("26000", "26300"))
        w.post(8, CALL.replace("26000", "26400"))
        await w.poll()
        w.obs.process(to.ChannelEvent(CH, 1, "delete", w.now, w.now))
        await w.poll()
        w.post(9, CALL.replace("26000", "26500"))
        w.now += timedelta(seconds=100)
        await w.poll()
        restart(w)
        text = w.trader.report_text(DAY)
        assert "Calls posted: 7. Bought 1, watched but not bought 2, never watched 4." in text
        assert "@105: an earlier entry or position on this option is still active (10:00 26000 CE @95, waiting)" in text
        assert "NIFTY 26200 CE @20-25: held by the reader: a target is not a possible price" in text
        assert "all 2 slots are in use" in text and "seen 100s after it arrived" in text
        assert "10:00 NIFTY 26000 CE @95: deleted by the teacher later" in text
        assert w.trader.report_text(DAY + timedelta(days=1)).endswith("No calls traded.")
    run(go())


def test_report_survives_an_unreadable_ledger_and_sends_long_ones_in_parts(tmp_path):
    w = world(tmp_path)
    for i in range(60):
        w.post(i + 1, f"Buy Nifty {20000 + 50 * i} ce @20/25\nTarget 33,4060+\nSl 7")
    text = w.trader.report_text(DAY)

    async def go():
        ok = w.bot.send
        n = [0]

        async def second_fails(t, buttons=None):
            n[0] += 1
            return None if n[0] == 2 else await ok(t, buttons)
        w.bot.send = second_fails
        assert not await w.trader.report(DAY)
        assert await w.trader.report(DAY)
        sent = [t.partition(" · ")[2] for t in w.texts()]
        assert "\n".join(sent) == text and len(sent) >= 2 and max(map(len, sent)) < 4000
    run(go())
    w.trader.ledger = tr.Ledger(tmp_path / "missing.db", CH)
    assert "could not be read" in w.trader.report_text(DAY)


# ============================================================================= settings
def test_settings_default_on_and_reject_typos(monkeypatch):
    s = tr.TraderSettings.from_env({}.get)
    assert s.corrections and s.fresh_replace                # the owner's release of 22 Dec 2026
    s = tr.TraderSettings.from_env({"TE_CORRECTIONS": "off", "TE_FRESH_REPLACE": "0"}.get)
    assert not s.corrections and not s.fresh_replace
    with pytest.raises(ValueError):
        tr.TraderSettings.from_env({"TE_CORRECTIONS": "maybe"}.get)


def test_reader_takes_the_target_setting(monkeypatch, tmp_path):
    got = {}

    def fake_run(session, observer, chat_id, notify):
        got[len(got)] = observer.policy.repair_targets

        async def done():
            pass
        return done()
    monkeypatch.setattr(reader, "cmd_run", fake_run)
    monkeypatch.setattr(reader, "single_instance", __import__("contextlib").nullcontext)
    env = {}
    monkeypatch.setattr(tt, "read_setting", lambda k: env.get(k))
    argv = ["run", "--chat-id", str(CH), "--db", str(tmp_path / "x.db"), "--notify", "none"]
    reader.main(argv)
    env["TE_REPAIR_TARGETS"] = "off"
    reader.main(argv)
    assert got == {0: True, 1: False}
