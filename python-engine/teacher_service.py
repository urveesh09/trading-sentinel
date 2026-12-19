"""Always-on runner for the teacher reader or trader (started by Windows Task Scheduler).

--program reader (default): runs `teacher_userclient.py run` (watch-only), log
data/teacher_reader.log. --program trader: runs `teacher_trader.py run` (paper or real
by TE_MODE), log data/teacher_trader.log. The child runs with no window and is started
again whenever it stops: after 1 minute, doubling up to 30 minutes while it keeps failing
quickly (so a broken login never turns into a burst of connections). Install with
scripts/teacher_reader_task.ps1 / scripts/teacher_trader_task.ps1.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import teacher_telegram as tt
from teacher_userclient import single_instance

ENGINE_DIR = Path(__file__).resolve().parent
LOG = ENGINE_DIR / "data" / "teacher_reader.log"
LOGS = {"reader": LOG, "trader": ENGINE_DIR / "data" / "teacher_trader.log"}
NAMES = {"reader": "Teacher watch", "trader": "Teacher trader"}
LOG_MAX_BYTES = 5_000_000
MIN_DELAY, MAX_DELAY = 60, 1800          # seconds between restarts
HEALTHY_RUN = 600                        # a run this long resets the delay
NOTIFY_EVERY = 1800                      # at most one "reader stopped" message per 30 min


def next_delay(previous: float, ran_for: float) -> float:
    if ran_for >= HEALTHY_RUN or not previous:
        return MIN_DELAY
    return min(MAX_DELAY, previous * 2)


def child_python() -> Path:
    exe = Path(sys.executable)
    if exe.name.lower() == "pythonw.exe" and exe.with_name("python.exe").exists():
        return exe.with_name("python.exe")   # pythonw has no console streams to hand on
    return exe


def rotate(path: Path) -> None:
    if path.exists() and path.stat().st_size > LOG_MAX_BYTES:
        path.replace(path.with_name(path.name + ".1"))


def note(path: Path, msg: str) -> None:
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} [service] {msg}\n")


def notify_owner(text: str):
    """sendMessage to the Teacher group (else the Sentinel bot chat). Returns an error class
    name or None; never the exception text, which can carry the request URL and so the token."""
    token, chat = tt.read_setting("TEACHER_BOT_TOKEN"), tt.read_setting("TEACHER_CHAT_ID")
    if not token or not chat:
        token, chat = tt.read_setting("TELEGRAM_BOT_TOKEN"), tt.read_setting("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return "not_configured"
    try:
        import httpx
        r = httpx.post(f"https://api.telegram.org/bot{token}/sendMessage",
                       json={"chat_id": chat, "text": text[:4000]}, timeout=15)
        return None if r.status_code == 200 else f"http_{r.status_code}"
    except Exception as exc:              # noqa: BLE001 - only the class name is kept
        return type(exc).__name__


def reader_command(chat_id: int, store_text: bool) -> list:
    cmd = [str(child_python()), "-u", str(ENGINE_DIR / "teacher_userclient.py"), "run", "--chat-id", str(chat_id)]
    return cmd + (["--store-text"] if store_text else [])


def trader_command() -> list:
    return [str(child_python()), "-u", str(ENGINE_DIR / "teacher_trader.py"), "run"]


def serve(chat_id: int, store_text: bool, program: str = "reader", strategy: str | None = None) -> None:
    log, name = LOGS[program], NAMES[program]
    log.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    if program == "trader" and strategy:
        env["TE_STRATEGY"] = strategy  # scope the task override to the trader child
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    delay, last_notice = 0.0, 0.0
    while True:
        rotate(log)
        note(log, f"starting the {program}" + (f" on {chat_id}" if program == "reader" else ""))
        started = time.monotonic()
        cmd = reader_command(chat_id, store_text) if program == "reader" else trader_command()
        with open(log, "ab") as out:
            code = subprocess.call(cmd, cwd=ENGINE_DIR, env=env, stdout=out, stderr=subprocess.STDOUT,
                                   creationflags=flags)
        ran_for = time.monotonic() - started
        delay = next_delay(delay, ran_for)
        note(log, f"{program} stopped (exit {code}) after {int(ran_for)} s; restarting in {int(delay)} s")
        if time.monotonic() - last_notice >= NOTIFY_EVERY or not last_notice:
            err = notify_owner(f"🧪 {name} stopped (exit {code}); restarting in {int(delay // 60)} min. "
                               f"Log: python-engine\\data\\{log.name}")
            last_notice = time.monotonic()
            if err:
                note(log, f"owner notice not sent ({err})")
        time.sleep(delay)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Keep the teacher reader or trader running")
    ap.add_argument("--program", choices=["reader", "trader"], default="reader")
    ap.add_argument("--chat-id", type=int)
    ap.add_argument("--store-text", action="store_true")
    ap.add_argument("--strategy", help="Pin only the trader strategy. TE_MODE still comes from settings.")
    args = ap.parse_args(argv)
    if args.strategy is not None:
        from teacher_trade import STRATEGIES
        if args.program != "trader" or args.strategy not in STRATEGIES:
            ap.error("--strategy requires --program trader and a supported strategy")
    if args.program == "reader" and args.chat_id is None:
        ap.error("--chat-id is required for the reader")
    lock = "teacher_service" if args.program == "reader" else "teacher_trader_service"
    with single_instance(ENGINE_DIR / "data" / lock):                  # one supervisor each
        serve(args.chat_id, args.store_text, args.program, args.strategy)
    return 0


if __name__ == "__main__":
    sys.exit(main())
