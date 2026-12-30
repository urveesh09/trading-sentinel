"""Teacher Execution: read one Telegram chat through the partner's own account.

A user-account client (Telethon, MTProto) logged in as the partner sees every
message the partner sees, including restricted channels, without anyone
adding a bot. This module only READS that one chat: it never sends, forwards,
reacts or marks anything in it, and it places no orders. Each post goes to
teacher_observer; the reading is printed and, by default, sent to the owner's
existing Sentinel bot chat (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID, sendMessage
only, so Sentinel's own update polling is untouched).

Settings (environment or python-engine/.env; never printed):
    TEACHER_TG_API_ID, TEACHER_TG_API_HASH   from my.telegram.org (partner's login)
The login file python-engine/data/teacher_partner.session grants full access
to the partner's Telegram account: keep it private; the partner can end it at
any time from Telegram > Settings > Devices.

    python teacher_userclient.py login                    # partner types phone + code once
    python teacher_userclient.py chats --search zero      # find the chat id by name
    python teacher_userclient.py run --chat-id -100... [--any-time] [--notify none]
"""
from __future__ import annotations

import argparse
import asyncio
import logging
import os
import sys
import unicodedata
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

import teacher_observer as to
import teacher_telegram as tt
from teacher_calendar import market_day

ENGINE_DIR = Path(__file__).resolve().parent
DEFAULT_SESSION = ENGINE_DIR / "data" / "teacher_partner"        # Telethon adds ".session"
DEFAULT_DB = ENGINE_DIR / "data" / "teacher_execution.db"
BACKFILL = 30            # recent messages re-read on every start (gap recovery)
FEW, PAGE = 10, 100      # posts one backup read asks for: the newest few, or as many as are missing (one request)
NOTIFY_PREFIX = "📨 Teacher reader (signal only)\n"
HISTORY_INTERVAL = 6.0
FAST_INTERVAL = 2.0      # TE_FAST_READ: seconds between two reads of the open channel (see fast_posts)
SELF_TEST = timedelta(minutes=2)      # ... it also runs this long after every start, whatever the hour
IST = timezone(timedelta(hours=5, minutes=30))


# ------------------------------------------------------------- translation
def _aware(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def message_to_event(chat_id: int, msg, kind: str, receipt_time: datetime) -> to.ChannelEvent | None:
    """A Telethon Message to a ChannelEvent; None for service messages."""
    if getattr(msg, "action", None) is not None:          # joins, pins, title changes
        return None
    posted = _aware(msg.date)
    revision, source = 0, posted
    if kind == "edit":
        if msg.edit_date is None:
            return None
        source = _aware(msg.edit_date)
        revision = int(source.timestamp())
    reply = getattr(msg, "reply_to", None)
    reply_to = getattr(reply, "reply_to_msg_id", None) if reply is not None else None
    author = getattr(msg, "post_author", None) or (str(msg.sender_id) if getattr(msg, "sender_id", None) else None)
    return to.ChannelEvent(
        channel_id=chat_id, message_id=int(msg.id), kind=kind, source_time=source,
        receipt_time=receipt_time, text=msg.message or "", revision=revision,
        reply_to=reply_to, author=author)


# ------------------------------------------------------------------ watcher
class Watcher:
    """Routes one chat's events to the observer and reports each reading."""

    def __init__(self, observer: to.TeacherObserver, notify=None) -> None:
        self.observer = observer
        self.notify = notify            # async callable(text) or None
        self.latest_id = 0
        self.missing: set[int] = set()  # message numbers that went by and that neither push nor a read brought yet

    def noted(self, mid: int, source: str = "push") -> None:
        """This number is here. Push that jumps ahead leaves the numbers between for the next read (check_latest)."""
        if source in ("push", "read") and 0 < self.latest_id < mid - 1:
            self.missing.update(range(max(self.latest_id + 1, mid - PAGE), mid))
        self.latest_id = max(self.latest_id, mid)
        self.missing.discard(mid)

    async def handle(self, event: to.ChannelEvent | None, quiet: bool = False, source: str = "push") -> to.Outcome | None:
        if event is None:
            return None
        started = asyncio.get_running_loop().time()
        outcome = self.observer.process(event)
        if outcome.status == to.IGNORED_SOURCE:
            return outcome
        self.noted(event.message_id, source)
        age = (event.receipt_time - event.source_time).total_seconds()
        elapsed = (asyncio.get_running_loop().time() - started) * 1000
        tt.log(f"msg {event.message_id} {event.kind}: {outcome.status} {outcome.decision} "
               f"{outcome.kind or '-'} {','.join(outcome.reasons) or '-'} "
               f"via={source} age_ms={age*1000:.0f} commit_ms={elapsed:.1f}")
        text = tt.describe(outcome)
        if text and outcome.decision == to.ENTRY_CANDIDATE:
            text = "Signal received. Waiting for trader checks.\n" + text.partition("\n")[2]
        elif outcome.decision == to.HOLD and outcome.reasons == ("duplicate_contract_open",):
            text = ("Repeat signal received. The trader checks for an active position.\n"
                    + text.partition("\n")[2].partition("\nWhy:")[0])
        elif outcome.decision == to.HOLD and "stale_signal" in outcome.reasons:
            text = (f"Skipped. Signal arrived {age:.1f}s after publication "
                    f"(limit {self.observer.policy.max_signal_age_sec:g}s).")
        # Only buys and holds reach the owner's chat; the channel posts ~130
        # price ticks a day ("95😞") that would bury them.
        if text and self.notify and not quiet and outcome.decision != to.NO_ACTION:
            try:
                await self.notify(f"{NOTIFY_PREFIX}msg {event.message_id}: {text}")
            except Exception as exc:     # a failed notice must never stop reading
                tt.log(f"notify failed: {type(exc).__name__}")
        return outcome


async def check_latest(client, entity, chat_id: int, watcher: Watcher, since: datetime,
                       now=lambda: datetime.now(timezone.utc)) -> None:
    """One read of everything push has not brought yet: the numbers that are missing and what came after them.

    30 Dec 2026: push was silent for 15 minutes. This read then asked for the newest post alone and took it
    only when it was the very next number, so 15 posts, two calls among them, never arrived. Now it asks for
    the newest few and for every number that went by. What it gets is complete down to its oldest post, so a
    number that is not in it does not exist (deleted, or a service post). Oldest first, through the same
    gates as push: a post that is too old is recorded as too late, never bought. One edited in its first
    seconds is left to push, which has its first text, and is recorded as an edit when push does not bring it.
    Push and this read share the same observer transaction and message key: the second one is a duplicate.
    """
    asked = watcher.latest_id
    if not asked:
        return
    low = min(watcher.missing | {asked + 1})
    many = min(PAGE, max(watcher.missing | {asked}) - low + 1 + FEW)
    # (Telethon asks Telegram for the newest `limit` posts and drops those up to min_id by itself)
    rows = sorted((m for m in await client.get_messages(entity, limit=many, min_id=low - 1) if m.id >= low), key=lambda m: m.id)
    received, limit = now(), watcher.observer.policy.max_signal_age_sec
    there = {m.id for m in rows}
    if len(rows) >= many and rows[0].id > low:           # more of them than it asked for: the older ones next time
        if many == PAGE:                      # (but never further back than one page)
            tt.log(f"channel read: more than {PAGE} posts behind, starting at {rows[0].id}")
            watcher.missing -= set(range(low, rows[0].id))
        else:
            watcher.missing.update(range(max(low, rows[0].id - PAGE + 2 * FEW), rows[0].id))
        low = rows[0].id
    top = max(there | {asked})
    watcher.missing -= {m for m in watcher.missing if low <= m <= top and m not in there}
    for msg in rows:
        if msg.id <= watcher.latest_id and msg.id not in watcher.missing:
            continue                          # push was first
        if getattr(msg, "chat_id", None) not in (chat_id, None):
            continue
        if getattr(msg, "date", None) is None or getattr(msg, "action", None) is not None:
            watcher.noted(msg.id, "history")  # nothing to read
            continue
        late = (received - _aware(msg.date)).total_seconds() > limit
        if _aware(msg.date) < since and not late or msg.edit_date is not None and not late:
            watcher.missing.add(msg.id)
            continue
        kind = "new" if msg.edit_date is None else "edit"
        await watcher.handle(message_to_event(chat_id, msg, kind, received), source="history")


async def take_new(rows, chat_id: int, watcher: Watcher, since: datetime, received: datetime, source: str) -> int:
    """New posts from the fast read, oldest first, each only if it is the very next one after the last known.
    The first that is not (a gap), or that is edited, old or from before the start, is noted as missing with
    everything after it: push or check_latest brings them. Returns how many were taken."""
    taken = 0
    rows = [m for m in sorted(rows, key=lambda m: m.id) if getattr(m, "chat_id", chat_id) in (chat_id, None)]
    for at, msg in enumerate(rows):
        if msg.id <= watcher.latest_id:
            continue                          # push was first
        plain = (msg.id == watcher.latest_id + 1 and getattr(msg, "date", None) is not None and msg.edit_date is None
                 and _aware(msg.date) >= since and getattr(msg, "chat_id", None) == chat_id)
        event = message_to_event(chat_id, msg, "new", received) if plain else None
        if event is None or (received - event.source_time).total_seconds() > watcher.observer.policy.max_signal_age_sec:
            watcher.missing.update(range(max(watcher.latest_id + 1, rows[-1].id - PAGE), rows[-1].id + 1))
            break
        await watcher.handle(event, source=source)
        taken += 1
    return taken


def in_session(local: datetime) -> bool:
    return market_day(local.date()) and 9*60+15 <= local.hour*60+local.minute < 15*60+15


def flood_note(client, request):
    """Telethon sleeps through Telegram's "slow down" by itself and only notes it here, by request."""
    return (getattr(client, "_flood_waited_requests", None) or {}).get(request.CONSTRUCTOR_ID)


async def fast_posts(client, entity, chat_id, watcher, since, now=lambda: datetime.now(timezone.utc)):
    """In market hours, ask Telegram every FAST_INTERVAL what is new in the channel, the way Telegram's
    own apps follow a channel that is open on the screen (updates.getChannelDifference). Push stays on
    beside it; whichever brings a post first is used, the other is a duplicate. One request at a time.
    Returns the reason as soon as Telegram wants a slower pace or keeps refusing: the 6 s read then goes
    on for the rest of the day (read_channel). A connection that is down is only waited for."""
    from telethon import errors, utils
    from telethon.tl import functions, types
    channel, Read = utils.get_input_channel(entity), functions.updates.GetChannelDifferenceRequest
    pts, wait, failures, refused, saw = None, FAST_INTERVAL, 0, 0, False
    reads, taken, slowest = 0, 0, 0.0
    filled = now() - timedelta(seconds=HISTORY_INTERVAL)
    clock = asyncio.get_running_loop().time

    def summary() -> str:
        return f"{reads} reads, {taken} posts before push, slowest {slowest*1000:.0f} ms"
    while True:
        await asyncio.sleep(wait)
        if not (in_session(now().astimezone(IST)) or now() - since < SELF_TEST):
            if reads:
                tt.log(f"fast channel read: {summary()}")
            pts, wait, failures, refused = None, FAST_INTERVAL, 0, 0
            reads, taken, slowest = 0, 0, 0.0
            continue
        noted, began = flood_note(client, Read), clock()
        try:
            if pts is None:                   # from now on: what came before is push's
                pts = (await client(functions.channels.GetFullChannelRequest(channel))).full_chat.pts
            diff = await client(Read(channel=channel, filter=types.ChannelMessagesFilterEmpty(), pts=pts,
                                     limit=100, force=False))
            took = clock() - began
            if isinstance(diff, types.updates.ChannelDifferenceTooLong):
                pts = diff.dialog.pts         # (too much at once: the read below has it)
                watcher.missing.add(watcher.latest_id + 1)
            else:
                pts = diff.pts
                taken += await take_new(getattr(diff, "new_messages", ()), chat_id, watcher, since, now(), "read")
            if watcher.missing and now() - filled >= timedelta(seconds=HISTORY_INTERVAL):
                filled = now()                # numbers that neither push nor this read brought
                await check_latest(client, entity, chat_id, watcher, since, now)
        except errors.FloodError as exc:
            return f"Telegram asked to wait {getattr(exc, 'seconds', None) or '?'} s"
        except Exception as exc:              # noqa: BLE001 - push still works
            failures += 1
            wait = min(30.0, FAST_INTERVAL * 2 ** failures)
            if isinstance(exc, errors.RPCError):
                pts, refused = None, refused + 1      # (its place in the channel may be what is refused)
                if refused >= 3:
                    return f"Telegram refused it {refused} times ({type(exc).__name__})"
            tt.log(f"fast channel read failed ({type(exc).__name__}), again in {wait:g} s, push still on")
            continue
        reads, slowest, failures, refused, wait = reads + 1, max(slowest, took), 0, 0, FAST_INTERVAL
        if not saw:
            saw = True
            tt.log(f"fast channel read works: {took*1000:.0f} ms, Telegram's own pace {diff.timeout or 1} s")
        if flood_note(client, Read) not in (None, noted):
            return f"Telegram asked to slow down (waited {took:.0f} s; {summary()})"
        if (diff.timeout or 0) > FAST_INTERVAL:
            if diff.timeout > HISTORY_INTERVAL:
                return f"Telegram wants {diff.timeout} s between these reads ({summary()})"
            wait = float(diff.timeout)


async def read_channel(client, entity, chat_id, watcher, since, fast: bool = True):
    """The channel read beside push: fast while Telegram allows it, else every 6 s until the next day."""
    while True:
        if fast:
            try:
                why = await fast_posts(client, entity, chat_id, watcher, since)
            except Exception as exc:          # noqa: BLE001 - never worse than the 6 s read
                why = type(exc).__name__
            tt.log(f"fast channel read off for today: {why}. Checking every {HISTORY_INTERVAL:g}s instead.")
        day = datetime.now(IST).date()
        await recent_posts(client, entity, chat_id, watcher, since,
                           until=(lambda local: local.date() != day) if fast else None)


async def recent_posts(client, entity, chat_id, watcher, since, until=None):
    """Push remains primary. No parallel requests or rapid retries on Telegram limits."""
    delay = HISTORY_INTERVAL
    while True:
        await asyncio.sleep(delay)
        local = datetime.now(IST)
        if until is not None and until(local):
            return
        if not in_session(local):
            delay = HISTORY_INTERVAL
            continue
        try:
            await check_latest(client, entity, chat_id, watcher, since)
            delay = HISTORY_INTERVAL
        except Exception as exc:
            # Telethon itself waits out most FloodWait errors. Never retry a longer wait early.
            delay = max(min(delay * 2, 300), getattr(exc, "seconds", 0) or 0)
            tt.log(f"recent posts check failed ({type(exc).__name__}), retry in {delay:g}s, push still on")


class ReaderNotices:
    """Keep informational Telegram sends off both incoming message paths."""
    def __init__(self, send):
        self.send = send
        self.queue = asyncio.Queue(maxsize=32)

    async def enqueue(self, text):
        try:
            self.queue.put_nowait(text)
        except asyncio.QueueFull:
            tt.log("Reader notice backlog full. Decision recorded locally.")

    async def run(self):
        while True:
            text = await self.queue.get()
            try:
                await self.send(text)
            except Exception as exc:
                tt.log(f"Reader notice failed ({type(exc).__name__})")
            finally:
                self.queue.task_done()


def owner_notifier():
    """sendMessage to the Teacher group (TEACHER_BOT_TOKEN + TEACHER_CHAT_ID) when it is set up,
    else to the owner's Sentinel bot chat; None when neither is configured."""
    import httpx
    token, chat = tt.read_setting("TEACHER_BOT_TOKEN"), tt.read_setting("TEACHER_CHAT_ID")
    if not token or not chat:
        token, chat = tt.read_setting("TELEGRAM_BOT_TOKEN"), tt.read_setting("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return None
    client = httpx.AsyncClient(timeout=15)
    sender = tt.Listener(token, observer=None, client=client)   # reuse its token-safe call()

    async def send(text: str) -> None:
        await sender.call("sendMessage", {"chat_id": chat, "text": text[:4000]})
    return send


# -------------------------------------------------------------- telethon
@contextmanager
def single_instance(session: Path):
    """One process per login. Two clients on one session at once can make
    Telegram revoke the login (AUTH_KEY_DUPLICATED), so refuse a second."""
    session.parent.mkdir(parents=True, exist_ok=True)
    fh = open(session.with_name(session.name + ".lock"), "a+")
    try:
        if os.name == "nt":
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        raise SystemExit("another teacher_userclient is already using this login; stop it first")
    try:
        yield
    finally:
        fh.close()


def _client(session: Path):
    from telethon import TelegramClient
    api_id, api_hash = tt.read_setting("TEACHER_TG_API_ID"), tt.read_setting("TEACHER_TG_API_HASH")
    if not api_id or not api_hash:
        raise SystemExit("TEACHER_TG_API_ID / TEACHER_TG_API_HASH are not set (python-engine/.env)")
    session.parent.mkdir(parents=True, exist_ok=True)
    # flood_sleep_threshold: obey Telegram's FloodWait by sleeping, never retrying early
    return TelegramClient(str(session), int(api_id), api_hash, flood_sleep_threshold=3600)


async def cmd_login(session: Path) -> None:
    client = _client(session)
    await client.start()          # prompts in this terminal: phone, code, 2FA password if set
    me = await client.get_me()
    print(f"Logged in as {me.first_name or ''} (id {me.id}). Session saved; keep it private.")
    await client.disconnect()


async def cmd_chats(session: Path, search: str) -> None:
    client = _client(session)
    await client.connect()
    if not await client.is_user_authorized():
        raise SystemExit("not logged in: run `python teacher_userclient.py login` first")
    def plain(s: str) -> str:   # fold styled Unicode letters (bold, script, full-width) and spacing
        return " ".join(unicodedata.normalize("NFKC", s or "").casefold().split())
    needle = plain(search)
    async for dialog in client.iter_dialogs(archived=None):
        if needle in plain(dialog.name):
            kind = "channel" if dialog.is_channel and not dialog.is_group else ("group" if dialog.is_group else "user")
            print(f"  chat_id {dialog.id}  {kind:<7}  {dialog.name}")
    await client.disconnect()


async def cmd_run(session: Path, observer: to.TeacherObserver, chat_id: int, notify) -> None:
    from telethon import events
    client = _client(session)
    await client.connect()
    if not await client.is_user_authorized():
        raise SystemExit("not logged in: run `python teacher_userclient.py login` first")
    notices = ReaderNotices(notify) if notify else None
    watcher = Watcher(observer, notices.enqueue if notices else None)
    entity = await client.get_entity(chat_id)
    name = getattr(entity, "title", None) or chat_id

    since = datetime.now(timezone.utc)

    # Gap recovery: re-read the latest messages. Duplicates are no-ops; anything
    # older than the signal-age limit is held as stale, never admitted.
    recent = [m async for m in client.iter_messages(entity, limit=BACKFILL)]
    now = datetime.now(timezone.utc)
    for msg in reversed(recent):
        # An edited message is re-read as its latest edit: its text is no longer
        # the original post's, so replaying it as "new" would be a false conflict.
        kind = "edit" if msg.edit_date is not None else "new"
        await watcher.handle(message_to_event(chat_id, msg, kind, now), quiet=True, source="startup")
    watcher.missing.clear()                   # (that list was complete)

    @client.on(events.NewMessage(chats=[chat_id]))
    async def on_new(ev):
        await watcher.handle(message_to_event(chat_id, ev.message, "new", datetime.now(timezone.utc)))

    @client.on(events.MessageEdited(chats=[chat_id]))
    async def on_edit(ev):
        await watcher.handle(message_to_event(chat_id, ev.message, "edit", datetime.now(timezone.utc)))

    @client.on(events.MessageDeleted())
    async def on_delete(ev):
        if ev.chat_id != chat_id:    # basic groups do not report the chat; those deletes are skipped
            return
        now = datetime.now(timezone.utc)
        for mid in ev.deleted_ids:
            await watcher.handle(to.ChannelEvent(chat_id, int(mid), "delete", now, now))

    tt.log(f"reading '{name}' ({chat_id}) as the partner; read only, no orders")
    fast = tt.onoff(tt.read_setting("TE_FAST_READ") or "on")
    tt.log(f"Push active. Channel read every {FAST_INTERVAL if fast else HISTORY_INTERVAL:g}s during market hours.")
    tasks = [asyncio.create_task(read_channel(client, entity, chat_id, watcher, since, fast))]
    if notices:
        tasks.append(asyncio.create_task(notices.run()))
        await notices.enqueue(f"{NOTIFY_PREFIX}Started on '{name}'. Read only, no orders.")
    try:
        await client.run_until_disconnected()
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)


# ---------------------------------------------------------------- history
def replay_history(observer: to.TeacherObserver, chat_id: int, messages, delay_sec: float = 1.0):
    """Judge past messages in time order as if each arrived delay_sec after posting.

    Only each message's current text is visible (edits show their final form;
    deleted messages are gone). Returns (message, event, outcome) rows."""
    rows = []
    for msg in sorted(messages, key=lambda m: (m.date, m.id)):
        posted = _aware(msg.date)
        event = message_to_event(chat_id, msg, "new", posted + timedelta(seconds=delay_sec))
        if event is None:
            continue
        rows.append((msg, event, observer.process(event)))
    return rows


def format_history(rows) -> str:
    counts: dict[str, int] = {}
    lines = []
    for msg, event, out in rows:
        counts[out.decision] = counts.get(out.decision, 0) + 1
        when = event.source_time.astimezone(to.IST).strftime("%a %d %b %H:%M:%S")
        reading = (tt.describe(out) or "").replace("\n", " | ")
        text = " / ".join(x.strip() for x in (msg.message or "").splitlines() if x.strip())
        edit_date = getattr(msg, "edit_date", None)
        edited = ""
        if edit_date:
            secs = int((_aware(edit_date) - _aware(msg.date)).total_seconds())
            edited = f" (edited {secs // 3600}h{secs % 3600 // 60:02d}m{secs % 60:02d}s after posting)"
        reply = f" reply-to {event.reply_to}" if event.reply_to else ""
        lines.append(f"[{when}] msg {event.message_id}{reply}{edited}\n  TEXT: {text[:300] or '(no text)'}\n"
                     f"  READ: {reading}\n")
    head = (f"{len(rows)} messages: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) + "\n\n")
    return head + "\n".join(lines)


async def cmd_history(session: Path, chat_id: int, days: float, policy: to.TeacherPolicy, out_path: Path) -> None:
    client = _client(session)
    await client.connect()
    if not await client.is_user_authorized():
        raise SystemExit("not logged in: run `python teacher_userclient.py login` first")
    entity = await client.get_entity(chat_id)
    since = datetime.now(timezone.utc) - timedelta(days=days)
    msgs = []
    async for m in client.iter_messages(entity, wait_time=1):   # newest first; paced like scrolling
        if _aware(m.date) < since:
            break
        msgs.append(m)
    await client.disconnect()
    observer = to.TeacherObserver(":memory:", policy)        # scratch ledger: never the live one
    try:
        report = format_history(replay_history(observer, chat_id, msgs))
    finally:
        observer.close()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(report, encoding="utf-8")
    tt.log(f"{len(msgs)} messages from '{getattr(entity, 'title', chat_id)}' judged; report: {out_path}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Teacher Execution partner-account reader (read only)")
    ap.add_argument("--session", default=str(DEFAULT_SESSION))
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("login")
    cp = sub.add_parser("chats")
    cp.add_argument("--search", required=True, help="part of the chat name")
    rp = sub.add_parser("run")
    rp.add_argument("--chat-id", type=int, required=True)
    rp.add_argument("--db", default=str(DEFAULT_DB))
    rp.add_argument("--any-time", action="store_true", help="skip the 09:15-15:30 IST entry window")
    rp.add_argument("--notify", choices=("owner", "none"), default="owner")
    rp.add_argument("--underlyings", default="NIFTY,SENSEX")
    rp.add_argument("--store-text", action="store_true",
                    help="keep each version's text in the local ledger (to see what edits change)")
    hp = sub.add_parser("history", help="judge the past N days as if live (scratch ledger)")
    hp.add_argument("--chat-id", type=int, required=True)
    hp.add_argument("--days", type=float, default=7)
    hp.add_argument("--out", required=True, help="report file (keep it outside the repo)")
    args = ap.parse_args(argv)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    session = Path(args.session)
    with single_instance(session):
        return _dispatch(args, session)


def _dispatch(args, session: Path) -> int:
    if args.cmd == "login":
        asyncio.run(cmd_login(session))
        return 0
    if args.cmd == "chats":
        asyncio.run(cmd_chats(session, args.search))
        return 0
    if args.cmd == "history":
        asyncio.run(cmd_history(session, args.chat_id, args.days, to.TeacherPolicy(channel_id=args.chat_id),
                                Path(args.out)))
        return 0
    policy = to.TeacherPolicy(
        channel_id=args.chat_id,
        enabled_underlyings=frozenset(u.strip().upper() for u in args.underlyings.split(",") if u.strip()))
    if args.any_time:
        policy = replace(policy, entry_window=None)
    policy = replace(policy, repair_targets=tt.onoff(tt.read_setting("TE_REPAIR_TARGETS") or "on"),
                     read_all=tt.onoff(tt.read_setting("TE_READ_ALL") or "on"))
    if args.store_text:
        policy = replace(policy, store_text=True)
    Path(args.db).parent.mkdir(parents=True, exist_ok=True)
    observer = to.TeacherObserver(args.db, policy)
    notify = owner_notifier() if args.notify == "owner" else None
    try:
        asyncio.run(cmd_run(session, observer, args.chat_id, notify))
    except KeyboardInterrupt:
        tt.log("stopped")
    finally:
        observer.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
