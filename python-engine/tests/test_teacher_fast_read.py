"""TE_FAST_READ: the channel read every 2 s beside push (offline: the real Telethon client on a fake connection)."""
import asyncio
import time
from datetime import timedelta, timezone
from types import SimpleNamespace

import pytest
from telethon import TelegramClient, errors
from telethon.sessions import MemorySession
from telethon.tl import functions, types

from tests.test_teacher_trader import CALL, CH, T0, World, run
import teacher_userclient as reader

CHANNEL = -CH - 1000000000000 if CH < -1000000000000 else 77
FULL, DIFF = functions.channels.GetFullChannelRequest, functions.updates.GetChannelDifferenceRequest
PAST = functions.messages.GetHistoryRequest
UTC0 = T0.astimezone(timezone.utc).replace(microsecond=0)


def post(mid, text=CALL, date=UTC0, **kw):
    return types.Message(id=mid, peer_id=types.PeerChannel(CHANNEL), date=date, message=text, post=True, **kw)


def diff(pts, *messages, timeout=None):
    if not messages:
        return types.updates.ChannelDifferenceEmpty(pts=pts, final=True, timeout=timeout)
    return types.updates.ChannelDifference(pts=pts, new_messages=list(messages), other_updates=[], chats=[], users=[],
                                           final=True, timeout=timeout)


class Telegram:
    """The other end of the connection: answers from a list, one per read, then "nothing new"."""

    def __init__(self, *answers, pts=100):
        self.answers, self.pts, self.asked, self.open, self.most = list(answers), pts, [], 0, 0
        self.past, self.past_asked = [], []      # what the channel holds, for the read of missing posts

    async def answer(self, request):
        self.open += 1
        self.most = max(self.most, self.open)
        await asyncio.sleep(0)
        self.open -= 1
        if isinstance(request, PAST):
            self.past_asked.append(request.limit)
            rows = sorted(self.past, key=lambda m: -m.id)[:request.limit]
            return types.messages.ChannelMessages(pts=self.pts, count=len(self.past), messages=rows, topics=[], chats=[], users=[])
        self.asked.append(request)
        if isinstance(request, FULL):
            return SimpleNamespace(full_chat=SimpleNamespace(pts=self.pts))
        got = self.answers.pop(0) if self.answers else diff(request.pts)
        if isinstance(got, BaseException):
            raise got
        return got(request) if callable(got) else got

    def send(self, request, ordered=False):
        return asyncio.ensure_future(self.answer(request))


async def client_on(tg):
    """The installed Telethon, with only its network connection replaced."""
    c = TelegramClient(MemorySession(), 1, "x", flood_sleep_threshold=3600)
    c._sender, c._loop = tg, asyncio.get_running_loop()

    async def entities(result):
        return None
    c.session.process_entities = lambda result: None
    return c


ENTITY = types.InputPeerChannel(CHANNEL, 5)


def chat_id():
    from telethon import utils
    return utils.get_peer_id(types.PeerChannel(CHANNEL))


@pytest.fixture
def fast(monkeypatch):
    """Two seconds pass at once; every pause is noted; the day is a session day."""
    pauses, now = [], [UTC0 + timedelta(seconds=1)]
    sleep = asyncio.sleep

    async def nap(sec, *a):
        if sec:
            pauses.append(sec)
            now[0] += timedelta(seconds=sec)
        await sleep(0)
    monkeypatch.setattr(reader, "asyncio", SimpleNamespace(**{**vars(asyncio), "sleep": nap}))
    logs = []
    monkeypatch.setattr(reader.tt, "log", logs.append)
    return SimpleNamespace(pauses=pauses, now=now, logs=logs, sleep=sleep)


async def follow(tg, watch, fast, since=UTC0, reads=6, client=None):
    """Run fast_posts until `reads` answers were given; (why it ended, or None when it was still going)."""
    client = client or await client_on(tg)
    task = asyncio.create_task(reader.fast_posts(client, ENTITY, chat_id(), watch, since, lambda: fast.now[0]))
    began = time.monotonic()
    while not task.done() and sum(isinstance(r, DIFF) for r in tg.asked) < reads and time.monotonic() - began < 5:
        await fast.sleep(0)
    for _ in range(5):
        await fast.sleep(0)
    if task.done():
        return task.result()
    task.cancel()
    await asyncio.gather(task, return_exceptions=True)
    return None


def watching(tmp_path, latest=1):
    w = World(tmp_path)
    w.obs.policy = reader.replace(w.obs.policy, channel_id=chat_id())
    w.ledger.channel_id = chat_id()
    watch = reader.Watcher(w.obs)
    watch.latest_id = latest
    return w, watch


def seen(w):
    return [(r["message_id"], r["kind"]) for r in w.obs.conn.execute("SELECT * FROM te_events ORDER BY event_id")]


# ============================================================================= reading
def test_a_new_post_is_taken_within_one_read_and_pushed_again_changes_nothing(tmp_path, fast):
    async def go():
        w, watch = watching(tmp_path)
        tg = Telegram(diff(101), diff(102, post(2)), diff(104, post(3, "95"), post(4, "98")))
        assert await follow(tg, watch, fast) is None
        assert seen(w) == [(2, "new"), (3, "new"), (4, "new")] and watch.latest_id == 4
        assert [r.pts for r in tg.asked if isinstance(r, DIFF)][:4] == [100, 101, 102, 104]      # each from where the last ended
        assert sum(isinstance(r, FULL) for r in tg.asked) == 1 and tg.most == 1                  # one request at a time
        assert set(fast.pauses) == {reader.FAST_INTERVAL}
        actions = len(w.obs.actions())
        out = await watch.handle(reader.message_to_event(chat_id(), post(2), "new", fast.now[0]))
        assert out.status == "DUPLICATE" and len(w.obs.actions()) == actions == 1
        assert any("fast channel read works" in m for m in fast.logs)
    run(go())


def test_the_read_and_push_store_the_very_same_post(tmp_path, fast):
    """Same author, text, reply and time: the second one is a plain duplicate, never a conflict."""
    a = reader.message_to_event(chat_id(), post(2, reply_to=types.MessageReplyHeader(reply_to_msg_id=1)), "new", UTC0)
    assert (a.channel_id, a.message_id, a.text, a.reply_to, a.source_time) == (chat_id(), 2, CALL, 1, UTC0)
    assert a.author == str(chat_id())


@pytest.mark.parametrize("rows", [
    [post(3)], [post(2, edit_date=UTC0), post(3)], [post(2, date=UTC0 - timedelta(seconds=1)), post(3)],
    [types.MessageEmpty(id=2, peer_id=None)], [types.MessageService(id=2, peer_id=types.PeerChannel(CHANNEL), date=UTC0,
                                                      action=types.MessageActionPinMessage()), post(3)],
    [types.Message(id=2, peer_id=types.PeerChannel(CHANNEL + 1), date=UTC0, message=CALL)], [post(1)]])
def test_what_is_not_plainly_the_next_post_is_left_to_push(tmp_path, fast, rows):
    async def go():
        w, watch = watching(tmp_path)
        assert await follow(Telegram(diff(105, *rows)), watch, fast, reads=2) is None
        assert seen(w) == [] and watch.latest_id == 1
        await watch.handle(reader.message_to_event(chat_id(), post(2), "new", fast.now[0]))    # push fills the gap
        assert seen(w) == [(2, "new")] and 2 not in watch.missing
    run(go())


def test_an_old_post_is_never_made_new(tmp_path, fast):
    async def go():
        w, watch = watching(tmp_path)
        fast.now[0] = UTC0 + timedelta(seconds=40)
        await follow(Telegram(diff(105, post(2))), watch, fast, reads=2)
        assert seen(w) == []
    run(go())


def test_a_gap_in_the_fast_read_is_filled_by_one_read_of_the_past(tmp_path, fast):
    """2 was deleted, 3 and 4 came with nobody pushing them: taken in order, one request, six seconds apart at most."""
    async def go():
        w, watch = watching(tmp_path)
        tg = Telegram(diff(101), diff(104, post(3, "95"), post(4)), diff(105, post(5, "101")))
        tg.past = [post(1, "x"), post(3, "95"), post(4)]
        assert await follow(tg, watch, fast, reads=8) is None
        assert seen(w) == [(3, "new"), (4, "new"), (5, "new")] and not watch.missing
        assert len(w.obs.actions()) == 1 and tg.past_asked == [reader.FEW + 3] and tg.most == 1
    run(go())


def test_too_much_at_once_is_read_from_the_past(tmp_path, fast):
    async def go():
        w, watch = watching(tmp_path)
        tg = Telegram(types.updates.ChannelDifferenceTooLong(
            dialog=types.Dialog(peer=types.PeerChannel(CHANNEL), top_message=9, read_inbox_max_id=0, read_outbox_max_id=0,
                                unread_count=0, unread_mentions_count=0, unread_reactions_count=0,
                                unread_poll_votes_count=0, notify_settings=types.PeerNotifySettings(), pts=900),
            messages=[], chats=[], users=[], final=True))
        tg.past = [post(1, "x"), post(2), post(3, "95")]
        assert await follow(tg, watch, fast, reads=3) is None
        assert seen(w) == [(2, "new"), (3, "new")] and len(w.obs.actions()) == 1 and len(tg.past_asked) == 1
    run(go())


def test_a_post_that_stays_missing_is_asked_for_every_six_seconds_and_no_faster(tmp_path, fast):
    async def go():
        w, watch = watching(tmp_path)
        edited = post(2, edit_date=UTC0)
        tg = Telegram(diff(102, edited))
        tg.past = [post(1, "x"), edited]
        assert await follow(tg, watch, fast, reads=12) is None                  # 24 seconds, one look every two
        assert watch.missing == {2} and seen(w) == [] and 3 <= len(tg.past_asked) <= 5
    run(go())


def test_push_in_the_middle_of_a_read(tmp_path, fast):
    async def go():
        w, watch = watching(tmp_path)
        client = await client_on(None)

        class Racing(Telegram):
            async def answer(self, request):
                got = await super().answer(request)
                if isinstance(request, DIFF) and watch.latest_id == 1:
                    await watch.handle(reader.message_to_event(chat_id(), post(2), "new", fast.now[0]))
                return got
        client._sender = tg = Racing(diff(103, post(2), post(3, "95")))
        assert await follow(tg, watch, fast, client=client, reads=3) is None
        assert seen(w) == [(2, "new"), (3, "new")] and len(w.obs.actions()) == 1
    run(go())


# ============================================================================= Telegram's limits
def test_telegrams_wait_is_kept_in_full_and_ends_the_fast_read_for_the_day(tmp_path, monkeypatch, fast):
    """Telethon sleeps through it without a word: noticed all the same, with what it brought."""
    slept = []

    async def nap(sec, *a):
        slept.append(sec)
        await fast.sleep(0)
    import telethon.client.users as users
    monkeypatch.setattr(users, "asyncio", SimpleNamespace(**{**vars(asyncio), "sleep": nap}))

    async def go():
        w, watch = watching(tmp_path)
        tg = Telegram(diff(101), errors.FloodWaitError(request=None, capture=23), diff(102, post(2)))
        why = await follow(tg, watch, fast, reads=50)
        assert "slow down" in why and slept == [23] and seen(w) == [(2, "new")]
        assert len(tg.asked) == 4                                   # nothing more after it
    run(go())


def test_a_wait_too_long_for_telethon_ends_it_at_once(tmp_path, fast):
    async def go():
        w, watch = watching(tmp_path)
        tg = Telegram(errors.FloodWaitError(request=None, capture=4000), diff(101, post(2)))
        why = await follow(tg, watch, fast, reads=50)
        assert "4000 s" in why and len(tg.asked) == 2 and seen(w) == []     # never asked again that day
    run(go())


def test_a_wait_noted_for_another_request_is_not_ours(tmp_path, fast):
    async def go():
        w, watch = watching(tmp_path)
        tg = Telegram()
        client = await client_on(tg)
        client._flood_waited_requests = {1: time.time() - 5, DIFF.CONSTRUCTOR_ID: time.time() - 5}
        assert await follow(tg, watch, fast, client=client) is None
    run(go())


@pytest.mark.parametrize("timeout,ends,pause", [(None, False, 2.0), (1, False, 2.0), (4, False, 4.0), (30, True, None)])
def test_telegrams_own_pace_is_respected(tmp_path, fast, timeout, ends, pause):
    async def go():
        w, watch = watching(tmp_path)
        tg = Telegram(*[diff(101 + n, timeout=timeout) for n in range(9)])
        why = await follow(tg, watch, fast, reads=5)
        assert (why is not None) == ends
        assert (f"{timeout} s" in why) if ends else fast.pauses[2] == pause
    run(go())


def test_a_dead_connection_is_waited_for_and_repeated_refusals_end_it(tmp_path, fast):
    async def go():
        w, watch = watching(tmp_path)
        tg = Telegram(*[ConnectionError()] * 8, diff(102, post(2)))
        assert await follow(tg, watch, fast, reads=10) is None                 # never given up for the network
        assert fast.pauses[:7] == [2, 4, 8, 16, 30, 30, 30] and max(fast.pauses) == 30
        assert watch.latest_id == 1                                            # (too old by then: push's)
        assert tg.asked[1].pts == tg.asked[9].pts == 100                       # its place is kept meanwhile
        refused = Telegram(*[errors.ChannelPrivateError(request=None)] * 9)
        why = await follow(refused, watch, fast, reads=50)
        assert "refused it 3 times" in why and len(refused.asked) == 6         # a fresh place each time
        with_too_long = Telegram(types.updates.ChannelDifferenceTooLong(
            dialog=types.Dialog(peer=types.PeerChannel(CHANNEL), top_message=9, read_inbox_max_id=0, read_outbox_max_id=0,
                                unread_count=0, unread_mentions_count=0, unread_reactions_count=0,
                                unread_poll_votes_count=0, notify_settings=types.PeerNotifySettings(), pts=900),
            messages=[post(2)], chats=[], users=[], final=True))
        assert await follow(with_too_long, watch, fast, reads=3) is None
        assert with_too_long.asked[2].pts == 900 and seen(w) == []
    run(go())


def test_a_database_that_is_busy_for_a_moment_only_delays_the_next_read(tmp_path, fast):
    async def go():
        w, watch = watching(tmp_path)
        real, calls = w.obs.process, []

        def busy(ev):
            calls.append(ev)
            if len(calls) == 1:
                raise RuntimeError("database is locked")
            return real(ev)
        w.obs.process = busy
        assert await follow(Telegram(diff(102, post(2)), diff(103, post(3, "95"))), watch, fast, reads=4) is None
        assert seen(w) == []                                                   # push brings 2, then the rest
    run(go())


# ============================================================================= when it runs
def test_only_in_session_and_just_after_a_start(tmp_path, fast):
    async def go():
        w, watch = watching(tmp_path)
        evening = UTC0 + timedelta(hours=9)
        fast.now[0] = evening
        tg = Telegram()
        client = await client_on(tg)
        task = asyncio.create_task(reader.fast_posts(client, ENTITY, chat_id(), watch, evening, lambda: fast.now[0]))
        while fast.now[0] < evening + timedelta(minutes=30):
            await fast.sleep(0)
        assert 50 <= sum(isinstance(r, DIFF) for r in tg.asked) <= 60          # two minutes, then silence
        assert any("fast channel read: 5" in m for m in fast.logs)
        fast.now[0] = UTC0 + timedelta(days=1)
        n = len(tg.asked)
        while len(tg.asked) < n + 5:
            await fast.sleep(0)
        assert isinstance(tg.asked[n], FULL)                                   # a new day starts at its own place
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
    run(go())


def test_the_six_second_read_takes_over_until_the_next_day(monkeypatch):
    calls, day = [], [T0]

    async def fast_posts(*a):
        calls.append(("fast", day[0].day))
        if len(calls) > 4:
            raise asyncio.CancelledError
        if len(calls) == 3:
            raise TypeError("anything")
        return "why"

    async def check(*a):
        calls.append(("history", day[0].day))
        day[0] += timedelta(days=1)

    async def nap(sec):
        assert sec == reader.HISTORY_INTERVAL
    monkeypatch.setattr(reader, "fast_posts", fast_posts)
    monkeypatch.setattr(reader, "check_latest", check)
    monkeypatch.setattr(reader, "in_session", lambda local: True)
    monkeypatch.setattr(reader, "datetime", SimpleNamespace(now=lambda tz: day[0]))
    monkeypatch.setattr(reader.asyncio, "sleep", nap)
    with pytest.raises(asyncio.CancelledError):
        run(reader.read_channel(None, None, CH, None, T0))
    d = T0.day
    assert calls == [("fast", d), ("history", d), ("fast", d + 1), ("history", d + 1), ("fast", d + 2)]


def test_switched_off_only_the_released_read_runs(monkeypatch):
    calls = []

    async def recent(*a, until=None):
        calls.append(until)
        raise asyncio.CancelledError
    monkeypatch.setattr(reader, "recent_posts", recent)
    with pytest.raises(asyncio.CancelledError):
        run(reader.read_channel(None, None, CH, None, T0, False))
    assert calls == [None]
