"""Offline integration checks for the running trader's transport and entry gates."""
import asyncio
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from tests.test_teacher_trader import (CALL, CALL2, CH, T0, TOKEN, TOKEN2, World, TradeRules,
                                 run, struct, tk, tr)
import teacher_userclient as reader


def message(mid=2, **kw):
    fields = dict(id=mid, chat_id=CH, date=T0, message=CALL, edit_date=None)
    return SimpleNamespace(**{**fields, **kw})


@pytest.mark.parametrize("push_first", [True, False])
def test_single_admission_if_history_and_push_race(tmp_path, push_first):
    w = World(tmp_path)
    notices = AsyncMock()
    watch = reader.Watcher(w.obs, notices)
    watch.latest_id = 1
    msg = message()
    now = T0 + timedelta(seconds=4)
    event = reader.message_to_event(CH, msg, "new", now)

    async def scenario():
        async def get(entity, **opts):
            assert opts == dict(limit=reader.FEW, min_id=1)
            if push_first:
                await watch.handle(event)
            return [msg]
        w.now = now
        await reader.check_latest(SimpleNamespace(get_messages=get), object(), CH, watch, T0, lambda: now)
        await watch.handle(event)
        await w.poll()
        assert len(w.trader.live) == len(w.obs.actions()) == notices.await_count == 1
        assert "Signal received" in notices.await_args.args[0]
        assert "Watching for entry" in w.texts()[0]
        await watch.handle(reader.message_to_event(CH, message(3), "new", now))
        assert "Repeat signal" in notices.await_args.args[0]
        await w.poll()
        assert len(w.trader.live) == 1
    run(scenario())


@pytest.mark.parametrize("kwargs", [{"edit_date": T0}, {"chat_id": CH+1}, {"date": T0-timedelta(seconds=1)}, {"id": 1}])
def test_recent_read_leaves_to_push_what_is_not_the_original_post(tmp_path, kwargs):
    w = World(tmp_path)
    watch = reader.Watcher(w.obs)
    watch.latest_id = 1
    client = SimpleNamespace(get_messages=AsyncMock(return_value=[message(**kwargs)]))
    run(reader.check_latest(client, None, CH, watch, T0, lambda: T0 + timedelta(seconds=1)))
    assert w.ledger.max_event() == 0 and watch.latest_id == 1
    run(watch.handle(reader.message_to_event(CH, message(), "new", T0 + timedelta(seconds=2))))      # push has it
    assert len(w.obs.actions()) == 1 and not watch.missing


def test_history_never_refreshes_a_stale_time(tmp_path):
    """A call that only the read brings, 36 s after it was posted: on record as too late, never bought."""
    w = World(tmp_path)
    notices = AsyncMock()
    watch = reader.Watcher(w.obs, notices)
    watch.latest_id = 1
    client = SimpleNamespace(get_messages=AsyncMock(return_value=[message()]))
    now = T0 + timedelta(seconds=36)
    run(reader.check_latest(client, None, CH, watch, T0, lambda: now))
    assert not w.obs.actions() and "36.0s" in notices.await_args.args[0]
    run(watch.handle(reader.message_to_event(CH, message(), "new", now)))
    assert not w.obs.actions() and w.ledger.max_event() == 1 and notices.await_count == 1


def test_real_frame_does_not_wait_for_receipt(tmp_path):
    async def scenario():
        w = World(tmp_path, rules=TradeRules(strategy="pinnacle_g_stretch3"))
        t = w.trader
        feed = t.feed = tk.TickFeed("", lambda: "", t.on_quote, clock=lambda: w.now)
        t.watch_chain = t.watch_legs = AsyncMock()
        w.post(1, CALL)
        w.post(2, CALL2)
        await w.poll()
        t.delivery = tr.Delivery(t)
        started, resume = asyncio.Event(), asyncio.Event()
        async def slow(text, buttons=None):
            started.set()
            await resume.wait()
            return 1
        w.bot.send = slow
        def packet(tok):
            b = bytearray(184)
            for i, val in ((0, tok), (4, 9600), (64, 650), (68, 9595), (124, 650), (128, 9600)):
                struct.pack_into(">I", b, i, val)
            return struct.pack(">H", len(b)) + b
        task = asyncio.create_task(t.delivery.run())
        try:
            await asyncio.sleep(.01)
            await asyncio.wait_for(feed.handle(b"\x00\x02"+packet(TOKEN)+packet(TOKEN2)), 1)
            await asyncio.wait_for(started.wait(), 1)
            assert w.live(1).held == w.live(2).held == 65
            assert w.store.db.execute("SELECT COUNT(*) FROM tt_fill_notices").fetchone()[0] == 2
            resume.set()
            await asyncio.wait_for(t.delivery.normal.join(), 1)
            assert not w.store.db.execute("SELECT 1 FROM tt_fill_notices").fetchone()
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
    run(scenario())


def test_delivery_order_after_loss_overflow_and_restart(tmp_path):
    async def scenario():
        w = World(tmp_path)
        w.post(1, CALL)
        await w.poll()
        t = w.trader
        t.delivery = tr.Delivery(t, capacity=1)
        await t.say("routine")
        await t.fill_notice(w.live(), "first")
        await t.fill_notice(w.live(), "second")
        assert t.delivery.normal.qsize() == 1
        w.bot.send = AsyncMock(return_value=None)
        await t.retry_fills()
        assert w.bot.send.await_count == 1 and "first" in w.bot.send.await_args.args[0]
        restarted = w.make()
        restarted.delivery = tr.Delivery(restarted)
        confirmed = asyncio.Event()
        sent = []
        async def acknowledge(text, buttons=None):
            sent.append(text)
            if len(sent) == 2:
                confirmed.set()
            return 100
        w.bot.send = acknowledge
        task = asyncio.create_task(restarted.delivery.run())
        try:
            await asyncio.wait_for(confirmed.wait(), 1)
            assert "first" in sent[0] and "second" in sent[1]
            assert not w.store.db.execute("SELECT 1 FROM tt_fill_notices").fetchone()
            assert await restarted.say("question", buttons=[("answer", "x")]) == 100
            assert await restarted.say("report", confirmed=True) == 100
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
    run(scenario())


def test_sqlite_commit_wakes_running_trader(tmp_path):
    async def scenario():
        w = World(tmp_path)
        runtime = SimpleNamespace(ledger=w.ledger, trader=w.trader, stop=asyncio.Event())
        task = asyncio.create_task(tr.Runtime.ledger_loop(runtime))
        try:
            await asyncio.sleep(.1)
            w.post(1, CALL)
            for _ in range(35):
                if w.trader.live:
                    break
                await asyncio.sleep(.01)
            assert len(w.trader.live) == 1
        finally:
            runtime.stop.set()
            await task
    run(scenario())


def fake_account(cash=25000, segments=("NFO", "BFO")):
    profile = dict(user_id="fixture", products=["MIS"], order_types=["LIMIT", "SL"], exchanges=segments)
    return SimpleNamespace(profile=AsyncMock(return_value=profile),
        margins=AsyncMock(return_value={"equity": {"available": {"cash": cash}}}),
        positions=AsyncMock(return_value={"net": []}), orders=AsyncMock(return_value=[]),
        instruments=AsyncMock(return_value="head\nrow\n"), close=AsyncMock())


@pytest.mark.parametrize("cash", [0, -1, None, "nan"])
def test_zero_negative_or_bad_cash_blocks_buys(cash):
    allowed, _, problems = run(tr.inspect_account(fake_account(cash), "MIS"))
    assert not allowed and problems


def test_route_disagreement_and_missing_profile_block_new_entries():
    rest = fake_account()
    profile = rest.profile.return_value
    rest.profile.side_effect = [profile, dict(profile, user_id="other")]
    assert not run(tr.inspect_account(rest, "MIS"))[0]
    rest.profile.side_effect = RuntimeError("network error")
    assert not run(tr.inspect_account(rest, "MIS"))[0]


def test_segment_guard_blocks_only_new_buys(tmp_path):
    async def scenario():
        w = World(tmp_path)
        w.trader.entry_segments = (await tr.inspect_account(fake_account(segments=["BFO"]), "MIS"))[0]
        assert w.trader.entry_segments == {"BFO"}
        w.post(1, CALL)
        await w.poll()
        await w.tick(96,95,96)
        assert not w.trader.live and "NFO" in w.texts()[-1]
        w.trader.entry_segments = {"NFO"}
        w.post(2, CALL2)
        await w.poll()
        await w.tick(96,95,96,token=TOKEN2)
        assert w.live(2).held == 65
        w.trader.entry_segments = frozenset()
        await w.tick(70,70,71,token=TOKEN2)
        assert w.live(2).held == 0 and w.live(2).sold_qty == 65
    run(scenario())


@pytest.mark.parametrize("mode,segments,expected", [
    ("paper", [], 0), ("real", [], 1), ("real", ["NFO"], 1), ("real", ["NFO","BFO"], 0)])
def test_read_only_check_reports_paper_and_live_separately(monkeypatch, capsys, mode, segments, expected):
    rest = fake_account(segments=segments)
    monkeypatch.setattr(tr, "KiteRest", lambda *a, **kw: rest)
    monkeypatch.setattr(tr, "load_config", lambda day: SimpleNamespace(order_proxy="set"))
    monkeypatch.setattr(tr.tt, "read_setting", {"TEACHER_CHAT_ID":"1","TEACHER_BOT_TOKEN":"fake"}.get)
    assert run(tr.check(tr.TraderSettings(mode=mode, owner_ids=frozenset({1})))) == expected
    assert ("NOT READY for both" in capsys.readouterr().out) == (len(segments) != 2)
    assert rest.profile.await_count == 2 and rest.close.await_count == 1


def test_access_refresh_and_revoke_while_waiting(tmp_path):
    async def scenario():
        w = World(tmp_path)
        t = w.trader
        t.entry_segments = frozenset()
        r = SimpleNamespace(trader=t, bot=w.bot, rest=fake_account(),
                            s=SimpleNamespace(mode="real", product="MIS", owner_ids={1}))
        await tr.Runtime.refresh_access(r)
        assert t.entry_segments == tr.OPTIONS
        w.post(1, CALL)
        await w.poll()
        r.rest = fake_account(segments=["BFO"])
        await tr.Runtime.refresh_access(r)
        assert t.entry_segments == {"BFO"}
        await w.tick(96, 95, 96)
        assert w.live(1).held == 0 and "NFO" in w.live(1).trade.end_reason
        r.s.owner_ids = set()
        await tr.Runtime.refresh_access(r)
        assert not t.entry_segments
    run(scenario())


def test_reader_notice_cannot_delay_next_history_read(tmp_path):
    async def scenario():
        w = World(tmp_path)
        busy, finish = asyncio.Event(), asyncio.Event()
        async def send(text):
            busy.set()
            await finish.wait()
        notices = reader.ReaderNotices(send)
        task = asyncio.create_task(notices.run())
        watch = reader.Watcher(w.obs, notices.enqueue)
        watch.latest_id = 1
        client = SimpleNamespace(get_messages=AsyncMock(side_effect=[[message()], [message(3)]]))
        try:
            for mid in (2, 3):
                await asyncio.wait_for(reader.check_latest(client, None, CH, watch, T0, lambda: T0), 1)
                await asyncio.wait_for(busy.wait(), 1)
                assert watch.latest_id == mid
            assert notices.queue.qsize() == 1
        finally:
            finish.set()
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
    run(scenario())


def test_history_honours_long_flood_wait(monkeypatch):
    delays = []
    async def sleep(delay):
        delays.append(delay)
        if len(delays) > 1:
            raise asyncio.CancelledError
    wait = RuntimeError()
    wait.seconds = 900
    monkeypatch.setattr(reader, "datetime", SimpleNamespace(now=lambda tz: T0.replace(hour=10, minute=5)))
    monkeypatch.setattr(reader, "check_latest", AsyncMock(side_effect=wait))
    monkeypatch.setattr(reader.asyncio, "sleep", sleep)
    with pytest.raises(asyncio.CancelledError):
        run(reader.recent_posts(None, None, CH, None, T0))
    assert delays == [reader.HISTORY_INTERVAL, 900]


@pytest.mark.parametrize("expiry,hour,minute,cutoff", [(False, 15, 1, "15:00"), (True, 14, 31, "14:30")])
def test_cutoff_explains_no_attempt_without_announcing_a_watch(tmp_path, expiry, hour, minute, cutoff):
    w = World(tmp_path)
    w.now = T0.replace(hour=hour, minute=minute) + timedelta(days=int(expiry))
    w.post(1, CALL)
    async def scenario():
        await w.poll()
        await w.clock(1)
        assert w.live().buy_attempts == 0
        assert not any("Watching for entry" in text for text in w.texts())
        assert cutoff in w.texts()[-1] and "No buy attempted" in w.texts()[-1]
        assert "Skipped" in w.trader.report_text(w.now.date())
    run(scenario())


def test_watch_cancel_status_distinguishes_attempts_and_uncertainty(tmp_path):
    w = World(tmp_path)
    w.post(1, CALL)
    run(w.poll())
    live = w.live()
    text = live.watch_ended("index_ran_without_oi")
    assert "open interest did not confirm" in text and "No buy attempted" in text
    live.buy_attempts = 2
    assert "No fill confirmed" in live.watch_ended("buy_not_filled")
    live.trade.end_reason = "buy_order_unclear"
    assert "uncertain" in live.watch_ended("buy_order_unclear")
    assert "No buy attempted" not in live.watch_ended("buy_order_unclear")


def test_cash_shortfall_includes_limit_fees_and_reserve(tmp_path):
    from decimal import Decimal
    w = World(tmp_path, wallet=Decimal("5572.49"))
    w.post(1, CALL.replace("@95 TARGET 110/130 SL 80", "@80 TARGET 90/105 SL 64"))
    async def scenario():
        await w.poll()
        await w.tick(81, 80, 81)
        assert w.live().buy_attempts == 0
        assert all(item in w.texts()[-1] for item in
                   ("₹5,601.09", "₹5,572.49", "₹28.60", "₹50 reserve", "₹85.00", "No buy attempted"))
    run(scenario())


def test_trailing_exit_reports_stop_and_fill_separately(tmp_path):
    w = World(tmp_path, rules=TradeRules(strategy="pinnacle_g_stretch3"))
    w.post(1, CALL)
    async def scenario():
        await w.poll()
        await w.tick(96, 95, 96)
        assert "Loss at SL ₹1,040.00 before costs" in w.texts()[-1]
        await w.tick(109, 109, 110)
        stop = w.live().trade.stop
        await w.tick(106, 105, 107)
        assert w.live().trade.end_reason == "protected"
        assert f"trailing stop triggered (SL {tr.money(stop)})" in w.texts()[-1]
        assert "65 at 105.00" in w.texts()[-1]
        assert "× 65: ₹96.00 → ₹105.00 (trailing stop)" in w.trader.report_text(w.now.date())
    run(scenario())


def test_delayed_pickup_and_active_repeat_get_explicit_outcomes(tmp_path):
    w = World(tmp_path)
    async def scenario():
        w.post(1, CALL)
        await w.poll()
        w.post(2, CALL)
        await w.poll()
        assert "still active" in w.texts()[-1]
        w.post(3, CALL2)
        w.now += timedelta(seconds=91)
        await w.poll()
        assert "91.0s after receipt" in w.texts()[-1] and len(w.trader.live) == 1
    run(scenario())
