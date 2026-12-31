"""Teacher Execution: Telegram Bot API listener (observe only).

Feeds posts from ONE chat into teacher_observer and, when asked, replies to
each post with how it was read. It never places an order and imports no
broker code. It uses its own bot token (TEACHER_BOT_TOKEN), separate from
the partner bot, so the two getUpdates consumers never steal each other's
updates. The token is read from the environment or python-engine/.env and is
never printed.

A bot sees a group's messages only when it is an admin there (or privacy mode
is off), and a channel's posts only when it is a channel admin. That suits a
test chat the owner controls. Reading the teacher's channel without a bot
admitted there needs a user-account client instead (phase 1, not built).

    python teacher_telegram.py discover                  # list chats the bot can see
    python teacher_telegram.py run --chat-id -100123...  # observe one chat
    python teacher_telegram.py run --chat-id ... --any-time   # ignore 09:15-15:30 (testing)
"""
from __future__ import annotations

import argparse
import asyncio
import logging
import os
import sys
from dataclasses import replace
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

import httpx

import teacher_observer as to
from teacher_parser import ENTRY_KINDS

API = "https://api.telegram.org"
ALLOWED_UPDATES = ["message", "edited_message", "channel_post", "edited_channel_post"]
ENGINE_DIR = Path(__file__).resolve().parent
DEFAULT_DB = ENGINE_DIR / "data" / "teacher_execution.db"
OFFSET_KEY = "telegram_offset"
TOKEN_ENV = "TEACHER_BOT_TOKEN"


def log(msg: str) -> None:
    print(f"{datetime.now().strftime('%H:%M:%S')} {msg}", flush=True)


def onoff(text) -> bool:
    raw = str(text).strip().lower()
    if raw in ("1", "on", "yes", "true"):
        return True
    if raw in ("0", "off", "no", "false"):
        return False
    raise ValueError(f"expected on or off, got {text!r}")


def read_setting(name: str) -> str | None:
    """Environment first, then python-engine/.env, then the repo .env."""
    if os.environ.get(name):
        return os.environ[name].strip()
    for path in (ENGINE_DIR / ".env", ENGINE_DIR.parent / ".env"):
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for line in lines:
            key, sep, value = line.strip().partition("=")
            if sep and key.strip() == name and not key.strip().startswith("#"):
                return value.strip().strip('"').strip("'") or None
    return None


class TelegramError(Exception):
    def __init__(self, code, description):
        super().__init__(f"Telegram error {code}: {description}")
        self.code = code


# ------------------------------------------------------------- translation
def update_to_event(update: dict, receipt_time: datetime) -> to.ChannelEvent | None:
    """One Bot API update to a ChannelEvent; None for anything not a post or edit."""
    for key, kind in (("message", "new"), ("channel_post", "new"),
                      ("edited_message", "edit"), ("edited_channel_post", "edit")):
        msg = update.get(key)
        if msg:
            break
    else:
        return None
    sender = msg.get("from") or {}
    if sender.get("is_bot") and not msg.get("sender_chat"):
        return None                      # other bots (our own replies never arrive)
    posted = datetime.fromtimestamp(msg["date"], tz=timezone.utc)
    revision, source = 0, posted
    if kind == "edit":
        if not msg.get("edit_date"):
            return None
        revision = int(msg["edit_date"])
        source = datetime.fromtimestamp(revision, tz=timezone.utc)
    reply = (msg.get("reply_to_message") or {}).get("message_id")
    author = msg.get("author_signature") or (str(sender["id"]) if sender.get("id") else None)
    return to.ChannelEvent(
        channel_id=int(msg["chat"]["id"]), message_id=int(msg["message_id"]), kind=kind,
        source_time=source, receipt_time=receipt_time,
        text=msg.get("text") or msg.get("caption") or "",
        revision=revision, reply_to=reply, author=author)


def _price(value: Decimal | None) -> str:
    return "-" if value is None else format(value.normalize(), "f")


_WHY = {"no_stop_zero_hero": "no stop loss is given (zero hero), so it is not traded",
        "overnight_call": "it is meant to be held to another day, and we sell everything the same day",
        "other_market": "it is not a NIFTY or SENSEX option",
        "stop_too_far": "the stop loss lost a digit, most likely"}


def describe(outcome: to.Outcome) -> str | None:
    """A short reply for the test chat; None when nothing should be said."""
    if outcome.status in (to.DUPLICATE, to.IGNORED_SOURCE):
        return None
    p = outcome.parsed
    why = ", ".join(_WHY.get(r) or r.replace("_", " ") for r in outcome.reasons)
    call = ""
    if p is not None and p.kind in ENTRY_KINDS and p.has_contract:
        entry = _price(p.entry_low) if p.entry_low == p.entry_high else f"{_price(p.entry_low)}-{_price(p.entry_high)}"
        targets = " / ".join(_price(t) + ("+" if o else "") for t, o in zip(p.targets, p.targets_open)) or "-"
        expiry = p.expiry.isoformat() if p.expiry else "nearest"
        call = (f"BUY {p.underlying or '?'} {p.strike} {p.option_type} @ {entry}\n"
                f"Targets {targets} | SL {_price(p.stop)} | expiry {expiry}")
        if p.targets_posted:
            call += f"\nTargets posted as {', '.join(_price(t) for t in p.targets_posted)}: read with the missing comma"
        if p.read_as:
            call += f"\nRead as: {'; '.join(p.read_as)}"
    if outcome.decision == to.ENTRY_CANDIDATE:
        return f"✅ WOULD ENTER (observe only, no order)\n{call}"
    if outcome.decision == to.HOLD and outcome.reasons == (to.CORRECTION,):
        named = " / ".join(f"{m.strike} {m.option_type}" for m in p.mentions)
        return f"✏️ The teacher's reply to call {outcome.call_id.split(':')[-1]} names {named}"
    if outcome.decision == to.HOLD:
        head = f"⏸ HELD - {(outcome.kind or 'message').lower().replace('_', ' ')}"
        return "\n".join(x for x in (head, call, f"Why: {why}" if why else "") if x)
    kind = (outcome.kind or "message").lower()
    link = f", linked to call {outcome.call_id.split(':')[-1]}" if outcome.call_id else ""
    return f"· ignored ({kind}{link})" + (f" - {why}" if why and why != "unlinked" else "")


# ----------------------------------------------------------------- listener
class Listener:
    def __init__(self, token: str, observer: to.TeacherObserver, reply: bool = True,
                 client: httpx.AsyncClient | None = None, poll_timeout: int = 25) -> None:
        self._token = token
        self.observer = observer
        self.reply = reply
        self.client = client or httpx.AsyncClient(timeout=poll_timeout + 15)
        self.poll_timeout = poll_timeout
        self._other_chats: set[int] = set()

    async def call(self, method: str, payload: dict | None = None) -> object:
        try:
            resp = await self.client.post(f"{API}/bot{self._token}/{method}", json=payload or {})
        except httpx.HTTPError as exc:     # never str(exc): its URL holds the token
            raise TelegramError("network", type(exc).__name__) from None
        try:
            body = resp.json()
        except ValueError:
            raise TelegramError(resp.status_code, "non-JSON response") from None
        if not body.get("ok"):
            raise TelegramError(body.get("error_code", resp.status_code), body.get("description", "?"))
        return body["result"]

    async def poll_once(self) -> int:
        offset = self.observer.get_state(OFFSET_KEY)
        payload = {"timeout": self.poll_timeout, "allowed_updates": ALLOWED_UPDATES}
        if offset is not None:
            payload["offset"] = int(offset)
        updates = await self.call("getUpdates", payload)
        for update in updates:
            await self.handle(update)
            self.observer.set_state(OFFSET_KEY, str(int(update["update_id"]) + 1))
        return len(updates)

    async def handle(self, update: dict) -> to.Outcome | None:
        event = update_to_event(update, datetime.now(timezone.utc))
        if event is None:
            return None
        outcome = self.observer.process(event)
        if outcome.status == to.IGNORED_SOURCE:
            if event.channel_id not in self._other_chats:
                self._other_chats.add(event.channel_id)
                log(f"ignoring chat {event.channel_id} (not the configured chat)")
            return outcome
        log(f"msg {event.message_id} {event.kind}: {outcome.status} {outcome.decision} "
            f"{outcome.kind or '-'} {','.join(outcome.reasons) or '-'}")
        text = describe(outcome) if self.reply else None
        if text:
            try:
                await self.call("sendMessage", {
                    "chat_id": event.channel_id, "text": text, "disable_notification": True,
                    "reply_parameters": {"message_id": event.message_id, "allow_sending_without_reply": True}})
            except TelegramError as exc:
                log(f"reply failed: {exc}")
        return outcome

    async def run_forever(self) -> None:
        me = await self.call("getMe")
        log(f"listening as @{me.get('username')} on chat {self.observer.policy.channel_id} (observe only)")
        backoff = 1
        while True:
            try:
                await self.poll_once()
                backoff = 1
            except TelegramError as exc:
                if exc.code == 401:
                    log("token rejected (401); check TEACHER_BOT_TOKEN")
                    raise
                log(f"poll failed: {exc}; retrying in {backoff}s")
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, 60)


async def discover(token: str) -> None:
    """List chats in pending updates without consuming them."""
    async with httpx.AsyncClient(timeout=20) as client:
        lst = Listener(token, observer=None, client=client)  # type: ignore[arg-type]
        me = await lst.call("getMe")
        updates = await lst.call("getUpdates", {"timeout": 0, "allowed_updates": ALLOWED_UPDATES})
        log(f"bot @{me.get('username')}: {len(updates)} pending update(s)")
        seen = {}
        for u in updates:
            msg = next((u[k] for k in ALLOWED_UPDATES if k in u), None)
            if msg:
                chat = msg["chat"]
                seen[chat["id"]] = (chat.get("type"), chat.get("title") or chat.get("username") or "")
        for chat_id, (kind, title) in seen.items():
            print(f"  chat_id {chat_id}  {kind}  {title}")
        if not seen:
            print("  no chats yet: add the bot to the test group as admin, post a message, run again")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Teacher Execution Telegram listener (observe only)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("discover")
    rp = sub.add_parser("run")
    rp.add_argument("--chat-id", type=int, required=True)
    rp.add_argument("--db", default=str(DEFAULT_DB))
    rp.add_argument("--any-time", action="store_true", help="skip the 09:15-15:30 IST entry window")
    rp.add_argument("--no-reply", action="store_true", help="log only; do not reply in the chat")
    rp.add_argument("--underlyings", default="NIFTY,SENSEX")
    args = ap.parse_args(argv)
    logging.getLogger("httpx").setLevel(logging.WARNING)   # its request log would show the token
    logging.getLogger("httpcore").setLevel(logging.WARNING)

    token = read_setting(TOKEN_ENV)
    if not token:
        print(f"{TOKEN_ENV} is not set (environment or python-engine/.env)", file=sys.stderr)
        return 2
    if args.cmd == "discover":
        asyncio.run(discover(token))
        return 0
    Path(args.db).parent.mkdir(parents=True, exist_ok=True)
    policy = to.TeacherPolicy(
        channel_id=args.chat_id,
        enabled_underlyings=frozenset(u.strip().upper() for u in args.underlyings.split(",") if u.strip()))
    if args.any_time:
        policy = replace(policy, entry_window=None)
    observer = to.TeacherObserver(args.db, policy)
    try:
        asyncio.run(Listener(token, observer, reply=not args.no_reply).run_forever())
    except KeyboardInterrupt:
        log("stopped")
    except TelegramError as exc:
        log(f"stopped: {exc}")
        return 1
    finally:
        observer.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
