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

ENGINE_DIR = Path(__file__).resolve().parent
DEFAULT_SESSION = ENGINE_DIR / "data" / "teacher_partner"        # Telethon adds ".session"
DEFAULT_DB = ENGINE_DIR / "data" / "teacher_execution.db"
BACKFILL = 30            # recent messages re-read on every start (gap recovery)
NOTIFY_PREFIX = "📨 Teacher reader (signal only)\n"
HISTORY_INTERVAL = 6.0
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

    async def handle(self, event: to.ChannelEvent | None, quiet: bool = False, source: str = "push") -> to.Outcome | None:
        if event is None:
            return None
        started = asyncio.get_running_loop().time()
        outcome = self.observer.process(event)
        if outcome.status == to.IGNORED_SOURCE:
            return outcome
        self.latest_id = max(self.latest_id, event.message_id)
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
    """One read on the existing connection. Only accelerate an unambiguous new post.

    No synthetic edits, reordering of missing predecessors, or replay of startup history.
    Push and this read share the same observer transaction and message key.
    """
    before = watcher.latest_id
    if not before:
        return
    rows = await client.get_messages(entity, limit=1, min_id=before)
    if not rows:
        return
    msg = rows[0]
    received = now()
    if (msg.id != watcher.latest_id + 1 or msg.edit_date is not None
            or _aware(msg.date) < since or getattr(msg, "chat_id", None) != chat_id):
        return
    event = message_to_event(chat_id, msg, "new", received)
    if event is None or (received - event.source_time).total_seconds() > watcher.observer.policy.max_signal_age_sec:
        return
    await watcher.handle(event, source="history")


async def recent_posts(client, entity, chat_id, watcher, since):
    """Push remains primary. No parallel requests or rapid retries on Telegram limits."""
    delay = HISTORY_INTERVAL
    while True:
        await asyncio.sleep(delay)
        local = datetime.now(IST)
        if local.weekday() >= 5 or not (9*60+15 <= local.hour*60+local.minute < 15*60+15):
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
    tt.log(f"Push active. Latest post check every {HISTORY_INTERVAL:g}s during market hours.")
    tasks = [asyncio.create_task(recent_posts(client, entity, chat_id, watcher, since))]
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
    if tt.read_setting("TE_REPAIR_TARGETS"):
        policy = replace(policy, repair_targets=tt.onoff(tt.read_setting("TE_REPAIR_TARGETS")))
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
