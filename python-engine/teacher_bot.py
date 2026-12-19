"""Teacher Execution group bot (TEACHER_BOT_TOKEN): notices and Exit / Keep buttons.

It posts only to the one group in TEACHER_CHAT_ID (the owner, the partner and the bot)
and only accepts button presses from that group. It is a separate bot from Sentinel's,
because Production's gateway already polls the Sentinel bot and two pollers on one
bot token break each other.

  python teacher_bot.py find-chat     # after adding the bot to the group and sending a message
  python teacher_bot.py test          # posts one test message to TEACHER_CHAT_ID

Errors are reported by class name only: a request URL carries the bot token.
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from typing import Awaitable, Callable, Optional

import httpx

import teacher_telegram as tt

API = "https://api.telegram.org"


class TeacherBot:
    def __init__(self, token: str, chat_id: Optional[int], *, http: Optional[httpx.AsyncClient] = None,
                 log=print):
        self.token, self.chat_id, self.log = token, chat_id, log
        self.http = http or httpx.AsyncClient(timeout=40.0)
        self.offset = 0

    async def _api(self, method: str, payload: dict, timeout: float = 20.0):
        try:
            r = await self.http.post(f"{API}/bot{self.token}/{method}", json=payload, timeout=timeout)
            body = r.json()
        except Exception as exc:          # noqa: BLE001 - never the text (holds the URL and token)
            self.log(f"telegram {method} failed ({type(exc).__name__})")
            return None
        if not body.get("ok"):
            self.log(f"telegram {method} refused ({str(body.get('description'))[:120]})")
            return None
        return body.get("result")

    async def send(self, text: str, buttons: Optional[list] = None) -> Optional[int]:
        """buttons: [(label, callback_data), ...] on one row. Returns the message id."""
        if self.chat_id is None:
            return None
        payload = {"chat_id": self.chat_id, "text": text[:4000], "disable_web_page_preview": True}
        if buttons:
            payload["reply_markup"] = {"inline_keyboard": [[{"text": t, "callback_data": d} for t, d in buttons]]}
        res = await self._api("sendMessage", payload)
        return None if res is None else res.get("message_id")

    async def edit(self, message_id: int, text: str) -> None:
        if self.chat_id is not None and message_id:
            await self._api("editMessageText", {"chat_id": self.chat_id, "message_id": message_id,
                                                "text": text[:4000]})

    async def poll(self, on_press: Callable[[str, str, Optional[int]], Awaitable[str]], stop: asyncio.Event) -> None:
        """Long-poll button presses. on_press(data, who, telegram_user_id) returns the toast text
        (the trader decides which accounts may press: TEACHER_OWNER_IDS)."""
        while not stop.is_set():
            res = await self._api("getUpdates", {"offset": self.offset, "timeout": 25,
                                                 "allowed_updates": ["callback_query"]}, timeout=35.0)
            if res is None:
                await asyncio.sleep(5)
                continue
            for upd in res:
                self.offset = max(self.offset, int(upd["update_id"]) + 1)
                cq = upd.get("callback_query")
                if not cq:
                    continue
                chat = ((cq.get("message") or {}).get("chat") or {}).get("id")
                if chat != self.chat_id:
                    await self._api("answerCallbackQuery", {"callback_query_id": cq["id"], "text": "Not here."})
                    continue
                who = (cq.get("from") or {}).get("first_name") or "someone"
                uid = (cq.get("from") or {}).get("id")
                try:
                    toast = await on_press(str(cq.get("data") or ""), who, uid)
                except Exception as exc:  # noqa: BLE001
                    self.log(f"button handler failed ({type(exc).__name__})")
                    toast = "Failed; see the log."
                await self._api("answerCallbackQuery", {"callback_query_id": cq["id"], "text": toast[:190]})


def settings() -> tuple:
    token = tt.read_setting("TEACHER_BOT_TOKEN")
    chat = tt.read_setting("TEACHER_CHAT_ID")
    return token, (int(chat) if chat else None)


async def _find_chat(token: str) -> int:
    bot = TeacherBot(token, None)
    res = await bot._api("getUpdates", {"timeout": 0, "allowed_updates": ["message", "my_chat_member"]})
    seen = {}
    for upd in res or []:
        for key in ("message", "my_chat_member"):
            chat = (upd.get(key) or {}).get("chat") or {}
            if chat.get("type") in ("group", "supergroup"):
                seen[chat["id"]] = chat.get("title")
    if not seen:
        print("No group seen yet. Add the bot to the group, send any message there, then run this again.")
        return 1
    for cid, title in seen.items():
        print(f"group {cid}: {title}")
    print("Put the right id in python-engine/.env as TEACHER_CHAT_ID=<id>.")
    return 0


async def _test(token: str, chat: Optional[int]) -> int:
    if chat is None:
        print("TEACHER_CHAT_ID is not set.")
        return 1
    mid = await TeacherBot(token, chat).send("🧪 Teacher bot test: this group will get the trade notices and "
                                             "Exit / Keep buttons.")
    print("sent" if mid else "not sent")
    return 0 if mid else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Teacher Execution group bot")
    ap.add_argument("command", choices=["find-chat", "test"])
    args = ap.parse_args(argv)
    token, chat = settings()
    if not token:
        print("TEACHER_BOT_TOKEN is not set in python-engine/.env")
        return 1
    return asyncio.run(_find_chat(token) if args.command == "find-chat" else _test(token, chat))


if __name__ == "__main__":
    sys.exit(main())
