"""[OUTAGE-2026-07-13] One way to page the operator.

There are sixteen copies of the same "POST to node-gateway /api/internal/notify"
block scattered across main.py, scheduler_setup.py, token_lifecycle.py,
ops_watchdogs.py, engine_auth.py, kite_client.py and market_calendar.py. This is
not an attempt to unify all of them -- that is a separate change with its own
blast radius. It is the one helper the outage fixes need, written once, with the
property those sixteen copies do not reliably have:

    IT SAYS SOMETHING IN THE LOG WHEN THE PAGE ITSELF FAILS.

On 2026-07-13 the engine ran unarmed for six hours and sent ZERO Telegram
messages. Part of that was watchdog logic (fixed separately); but an alert path
that can fail silently means you cannot even tell the difference between "the
system was healthy" and "the system was screaming into a void". A page that
might vanish without trace is not a page.
"""
from __future__ import annotations

import httpx
import structlog

from config import settings

logger = structlog.get_logger()

NOTIFY_TIMEOUT_SEC = 5.0


def _first_try(resp) -> bool | None:
    """[O25M] The gateway's answer to /api/internal/notify: whether Telegram took the alert on its first try
    (False: the gateway keeps retrying it). None when it does not say. Acceptance is never receipt."""
    try:
        value = resp.json().get("delivered")
    except Exception:
        return None
    return value if isinstance(value, bool) else None


async def notify_operator(message: str, *, event: str = "operator_alert") -> bool:
    """Send `message` to the operator via node-gateway's Telegram relay.

    Returns True if node accepted it. Never raises -- an alert that takes down
    the caller is worse than the condition it was reporting.

    Logs at ERROR when delivery fails, so a silent alert path is at least a LOUD
    silent alert path. `docker logs python-engine | grep operator_alert_failed`
    is then the difference between "nothing was wrong" and "we could not tell
    you what was wrong".
    """
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{settings.CONTAINER_A_URL}/api/internal/notify",
                json={"message": message},
                headers={"X-Internal-Secret": settings.INTERNAL_API_SECRET},
                timeout=NOTIFY_TIMEOUT_SEC,
            )
            resp.raise_for_status()
        first_try = _first_try(resp)
        if first_try is False:
            # [O25M] Accepted, not yet by Telegram: the gateway retries it in the background (dead-letter after).
            logger.warning("operator_alert_queued", event_type=event, telegram_first_try=False)
        else:
            logger.info("operator_alert_sent", event_type=event, telegram_first_try=first_try)
        return True
    except Exception as e:
        logger.error(
            "operator_alert_failed",
            event_type=event,
            error=str(e),
            undelivered_message=message[:200],
        )
        return False


# --- [PL01 2026-12-02] a formatted owner message with a sticker ------------------------------------------------------
# The gateway's relay sends plain text only. The partner P&L levels need bold text and a sticker in the owner's chat,
# so they go straight to Telegram with the owner's bot (as penny_hourly_report does); the gateway relay is the
# fallback only when the direct text send provably did not go (no connection, or Telegram refused it).

async def notify_operator_message(message: str, *, bold: bool = False, sticker: str | None = None,
                                  sticker_emoji: str | None = None, event: str = "operator_alert") -> bool:
    """Send ``message`` (all bold when ``bold``) and then the bundled ``sticker`` to the owner's chat. True when
    Telegram or the gateway took the text. Never raises."""
    from partner_bot import sticker_file, utf16_len
    token, chat = settings.TELEGRAM_BOT_TOKEN, settings.TELEGRAM_CHAT_ID
    if not token or not chat:
        return await notify_operator(message, event=event)
    api = f"https://api.telegram.org/bot{token}"
    body: dict = {"chat_id": str(chat), "text": message, "disable_web_page_preview": True}
    if bold:
        body["entities"] = [{"type": "bold", "offset": 0, "length": utf16_len(message)}]
    try:
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.post(f"{api}/sendMessage", json=body, timeout=NOTIFY_TIMEOUT_SEC)
            except (httpx.ConnectError, httpx.ConnectTimeout):
                logger.warning("operator_direct_unsent", event_type=event)
                return await notify_operator(message, event=event)
            try:
                ok = resp.status_code == 200 and bool(resp.json().get("ok"))
            except Exception:
                ok = False
            if not ok:
                logger.warning("operator_direct_refused", event_type=event, status=resp.status_code)
                return await notify_operator(message, event=event)
            logger.info("operator_direct_sent", event_type=event)
            path = sticker_file(sticker)
            if sticker and path is None:
                logger.warning("operator_sticker_missing", event_type=event, sticker=sticker)
            if path is not None:
                data = {"chat_id": str(chat)}
                if sticker_emoji:
                    data["emoji"] = sticker_emoji
                try:
                    sresp = await client.post(f"{api}/sendSticker", data=data,
                                              files={"sticker": (path.name, path.read_bytes(), "image/webp")},
                                              timeout=NOTIFY_TIMEOUT_SEC)
                    if sresp.status_code != 200:
                        logger.warning("operator_sticker_failed", event_type=event, status=sresp.status_code)
                except Exception as exc:
                    logger.warning("operator_sticker_failed", event_type=event, error=type(exc).__name__)
            return True
    except Exception as exc:
        # A timeout after the request left may have arrived: no second send (no duplicate), but loud.
        logger.error("operator_alert_failed", event_type=event, error=type(exc).__name__,
                     undelivered_message=message[:200])
        return False
