"""[PL01 2026-12-02] The partner's P&L levels against the day's starting amount: congratulations at +25%/+50%,
warnings back at +50/+25/+10% and back at the start, and warnings at -25%/-50%, the partner's each with a sticker,
the owner told every level, each repeating after a 5-point buffer. Messages only."""
import asyncio
import json
from datetime import timedelta

import httpx
import pytest
from PIL import Image

from config import settings
import operator_alert
import partner_bot
import partner_pnl_levels as lv
import partner_watch as pw
from tests.test_partner_broker_sync import kite, partner_app  # noqa: F401
from tests.test_partner_watch import D, _clocked, _login, _market, _messages, _o, watch  # noqa: F401

START = 10_000.0


def _walk(levels, path, start=START, bid=True):
    """Feed P&L shares (of ``start``) one tick each; the levels fired at each."""
    out = []
    for share in path:
        value = share * start
        out.append(sorted(lv.step(levels, start, value if bid else None, value)))
    return out


# --- the rule ------------------------------------------------------------------------------------------------------

def test_plus_25_is_told_on_each_rise_past_it_after_the_buffer():
    levels = lv.Levels("2026-12-02")
    fired = _walk(levels, [0.10, 0.251, 0.249, 0.252, 0.24, 0.26, 0.19, 0.26])
    # 25.1%: congratulations. Hovering at 24.9/25.2/24/26: the warning back at 25% once, no second congratulation.
    assert fired == [[], ["UP25"], ["DOWN25"], [], [], [], [], ["UP25"]]
    assert levels.told == {"UP25": 2, "DOWN25": 1}


def test_a_jump_marks_every_level_and_tells_the_most_severe():
    levels = lv.Levels("d")
    fired = lv.step(levels, START, 6000.0, 6000.0)
    assert sorted(fired) == ["UP25", "UP50"]
    assert lv.for_partner(fired) == "UP50" and lv.for_owner(fired) == "UP50"
    crash = lv.step(levels, START, -3000.0, -3000.0)                   # +60% to -30% in one read
    assert sorted(crash) == ["DOWN10", "DOWN25", "DOWN50", "LOSS25", "START"]
    assert lv.for_partner(crash) == "LOSS25" and lv.for_owner(crash) == "LOSS25"


def test_every_level_has_a_message_for_both_and_a_place_in_the_order():
    names = {*lv.UP_LEVELS, *lv.DOWN_LEVELS, *lv.LOSS_LEVELS, "START"}
    assert set(lv.PARTNER) == set(lv.OWNER) == set(lv.PARTNER_ORDER) == set(lv.OWNER_ORDER) == names
    assert all(m.sticker for m in lv.PARTNER.values())


@pytest.mark.parametrize("path, heard", [
    ((0.60, 0.40), "DOWN50"),
    ((0.30, 0.08), "DOWN10"),                                           # 25% and 10% in one read
    ((0.60, 0.08), "DOWN10"),                                           # 50%, 25% and 10%
    ((0.12, 0.03), "START"),                                            # 10% and the start
    ((0.60, 0.00), "START"),                                            # every fall level down to the start
    ((0.60, -0.10), "START"),                                           # past the start, short of -25%
    ((0.12, -0.30), "LOSS25"),
])
def test_a_fall_through_several_levels_tells_both_the_lowest_line(path, heard):
    levels = lv.Levels("d")
    _walk(levels, path[:1])
    fired = lv.step(levels, START, path[1] * START, path[1] * START)
    assert lv.for_partner(fired) == heard and lv.for_owner(fired) == heard


def test_the_way_down_from_over_50_tells_each_level_then_the_start():
    levels = lv.Levels("d")
    fired = _walk(levels, [0.55, 0.50, 0.30, 0.25, 0.12, 0.10, 0.04, 0.01])
    assert fired == [["UP25", "UP50"], ["DOWN50"], [], ["DOWN25"], [], ["DOWN10"], ["START"], []]
    # 0.04 x 10,000 = 400 is inside the start band (min(500, 2,000) = 500): START once, not again at 0.01.


def test_start_band_is_five_percent_capped_at_2000():
    assert lv.start_band(10_000) == 500 and lv.start_band(100_000) == 2000
    levels = lv.Levels("d")
    lv.step(levels, 100_000.0, 12_000.0, 12_000.0)                     # +12%: armed
    assert "START" not in lv.step(levels, 100_000.0, 2_500.0, 2_500.0)  # 2.5%, outside Rs 2,000
    assert "START" in lv.step(levels, 100_000.0, 1_900.0, 1_900.0)


def test_a_day_that_peaks_at_15_percent_still_gets_the_10_percent_warning():
    levels = lv.Levels("d")
    assert _walk(levels, [0.15, 0.10]) == [[], ["DOWN10"]]


def test_losses_tell_minus_25_and_minus_50_and_again_after_a_recovery():
    levels = lv.Levels("d")
    fired = _walk(levels, [-0.10, -0.25, -0.30, -0.50, -0.46, -0.44, -0.52, -0.19, -0.26])
    assert fired == [[], ["LOSS25"], [], ["LOSS50"], [], [], ["LOSS50"], [], ["LOSS25"]]


def test_good_news_needs_a_bid_but_a_warning_takes_the_last_price():
    levels = lv.Levels("d")
    assert lv.step(levels, START, None, 3000.0) == []                  # no bid: no congratulation, nothing armed
    lv.step(levels, START, 3000.0, 3000.0)                             # with a bid: +30%, congratulated, armed
    assert lv.step(levels, START, None, 2000.0) == ["DOWN25"]           # thin book: the last price warns
    assert lv.step(levels, START, None, None) == []                    # nothing known: nothing


def test_money_added_during_the_day_moves_no_level():
    levels = lv.Levels("d")
    lv.step(levels, 10_000.0, 3_000.0, 3_000.0)                        # +30% on 10k
    assert lv.step(levels, 30_000.0, 3_000.0, 3_000.0) == []           # 20k added: 10% of 30k, no warning
    assert lv.step(levels, 30_000.0, 2_900.0, 2_900.0) == []           # the warnings it passed are not armed
    assert lv.step(levels, 30_000.0, 8_000.0, 8_000.0) == ["UP25"]     # a real rise is told


def test_still_true_at_send_time():
    assert lv.still_true("UP25", START, 2300.0, 2300.0)                # 23%: within the buffer
    assert not lv.still_true("UP25", START, 1900.0, 1900.0)
    assert lv.still_true("DOWN25", START, None, 2900.0)
    assert not lv.still_true("DOWN25", START, 3100.0, 3100.0)
    assert lv.still_true("LOSS50", START, -4600.0, -4600.0)
    assert not lv.still_true("LOSS50", START, -4400.0, -4400.0)
    assert lv.still_true("START", START, 900.0, 900.0)                  # 9%: within the buffer over the Rs 500 band
    assert not lv.still_true("START", START, 1100.0, 1100.0)
    assert not lv.still_true("UP25", None, 3000.0, 3000.0)


def test_state_round_trips_through_json():
    levels = lv.Levels("2026-12-02")
    _walk(levels, [0.3, 0.2])
    again = lv.Levels.from_json(json.loads(json.dumps(levels.to_json())))
    assert again.to_json() == levels.to_json()


def test_the_owner_approved_words():
    assert lv.PARTNER["UP25"].text == ("Congratulations, you are 25% positive from starting amount. "
                                       "Let us keep it that way.")
    assert lv.PARTNER["UP50"].text.startswith("Congratulations, you are 50% positive")
    assert lv.PARTNER["DOWN50"].text == "You are at 50% profit. Please sell it all and take a 5 minute breather."
    assert "sell everything and conserve profit" in lv.PARTNER["DOWN25"].text
    assert "You are in danger" in lv.PARTNER["DOWN10"].text
    assert lv.PARTNER["LOSS25"].text == "You are down 25%. Please take a break."
    assert lv.PARTNER["LOSS50"].text.startswith("Please stop for the day and save money for tomorrow.")
    assert lv.OWNER["UP25"].text == "Partner has crossed 25% in profit. Please congratulate him."
    assert lv.OWNER["DOWN25"].text == "The profit of the partner is falling below 25%. Please call and stop them."
    assert lv.OWNER["DOWN50"].text == ("The profit of the partner has fallen back to 50%. Please ask them to sell and "
                                       "take a 5 minute breather.")
    assert lv.OWNER["DOWN10"].text == ("The profit of the partner has fallen back to 10%. They are in danger. "
                                       "Please call and stop them.")
    assert lv.PARTNER["START"].text == ("You are back at your starting amount. Please take a break or stop for the "
                                        "day.")
    assert lv.PARTNER["START"].sticker == "partner-sigh.webp"
    assert lv.OWNER["DOWN50"].sticker is None and lv.OWNER["DOWN10"].sticker is None
    assert not lv.PARTNER["UP25"].bold
    assert all(lv.PARTNER[n].bold for n in ("DOWN50", "DOWN25", "DOWN10", "START", "LOSS25", "LOSS50"))
    assert all(m.bold for m in lv.OWNER.values())
    assert not any("₹" in m.text for m in lv.OWNER.values())         # the owner hears no money figures (N09b)


def test_every_sticker_is_a_telegram_static_sticker():
    names = {m.sticker for m in (*lv.PARTNER.values(), *lv.OWNER.values()) if m.sticker}
    assert names == {"partner-confetti.webp", "partner-stop.webp", "partner-radiation.webp", "partner-fire.webp",
                     "partner-danger.webp", "partner-blast.webp", "partner-sigh.webp"}
    for name in names:
        path = partner_bot.sticker_file(name)
        assert path is not None and path.stat().st_size < 512 * 1024
        with Image.open(path) as im:
            assert im.format == "WEBP" and max(im.size) == 512 and im.mode == "RGBA"
    assert partner_bot.sticker_file("../config.py") is None and partner_bot.sticker_file("nope.webp") is None


# --- the transports --------------------------------------------------------------------------------------------------

@pytest.fixture
def telegram(monkeypatch):
    calls, responses = [], []
    client = httpx.AsyncClient

    def handle(request):
        method = request.url.path.rsplit("/", 1)[-1]
        payload = request.content if method == "sendSticker" else json.loads(request.content)
        calls.append((str(request.url), method, payload))
        status = responses.pop(0) if responses else 200
        if isinstance(status, Exception):
            raise status
        return httpx.Response(status, json={"ok": status == 200, "result": {"message_id": len(calls)}})

    monkeypatch.setattr(httpx, "AsyncClient", lambda: client(transport=httpx.MockTransport(handle)))
    monkeypatch.setattr(settings, "PARTNER_BOT_ENABLED", True)
    monkeypatch.setattr(settings, "PARTNER_TELEGRAM_BOT_TOKEN", "PARTNERTOKEN")
    monkeypatch.setattr(settings, "PARTNER_TELEGRAM_CHAT_ID", "12345678")
    monkeypatch.setattr(settings, "TELEGRAM_BOT_TOKEN", "OWNERTOKEN")
    monkeypatch.setattr(settings, "TELEGRAM_CHAT_ID", "87654321")
    return calls, responses


@pytest.mark.asyncio
async def test_partner_text_in_bold_then_its_sticker(telegram):
    calls, _ = telegram
    text = lv.PARTNER["DOWN10"].text
    result = await partner_bot.send_partner_result(text, bold=True, sticker_after="partner-fire.webp",
                                                   sticker_emoji="🔥")
    assert result.delivered
    assert [c[1] for c in calls] == ["sendMessage", "sendSticker"]
    assert calls[0][2]["entities"] == [{"type": "bold", "offset": 0, "length": partner_bot.utf16_len(text)}]
    assert "PARTNERTOKEN" in calls[1][0] and b'filename="partner-fire.webp"' in calls[1][2]
    assert partner_bot.sticker_file("partner-fire.webp").read_bytes() in calls[1][2]


@pytest.mark.asyncio
async def test_no_sticker_when_the_text_did_not_go(telegram):
    calls, responses = telegram
    responses.append(500)
    result = await partner_bot.send_partner_result("x", sticker_after="partner-fire.webp")
    assert not result.delivered and [c[1] for c in calls] == ["sendMessage"]


@pytest.mark.asyncio
async def test_a_failed_sticker_never_fails_the_message(telegram):
    calls, responses = telegram
    responses.extend([200, 400])
    result = await partner_bot.send_partner_result("x", sticker_after="partner-fire.webp")
    assert result.delivered and [c[1] for c in calls] == ["sendMessage", "sendSticker"]


@pytest.mark.asyncio
async def test_owner_message_bold_with_sticker_in_the_owner_chat(telegram):
    calls, _ = telegram
    m = lv.OWNER["DOWN25"]
    assert await operator_alert.notify_operator_message(m.text, bold=True, sticker=m.sticker, sticker_emoji=m.emoji)
    assert [c[1] for c in calls] == ["sendMessage", "sendSticker"]
    assert all("OWNERTOKEN" in c[0] for c in calls)
    assert calls[0][2]["chat_id"] == "87654321" and calls[0][2]["entities"][0]["type"] == "bold"
    assert b"87654321" in calls[1][2] and b'filename="partner-radiation.webp"' in calls[1][2]


@pytest.mark.asyncio
async def test_owner_message_falls_back_to_the_gateway_only_when_provably_unsent(telegram, monkeypatch):
    calls, responses = telegram
    relayed = []

    async def relay(message, *, event="operator_alert"):
        relayed.append(message)
        return True

    monkeypatch.setattr(operator_alert, "notify_operator", relay)
    responses.append(403)                                               # refused: the relay sends it
    assert await operator_alert.notify_operator_message("a", bold=True)
    responses.append(httpx.ConnectError("no route"))                    # never left: the relay sends it
    assert await operator_alert.notify_operator_message("b", bold=True)
    responses.append(httpx.ReadTimeout("slow"))                         # may have arrived: no second send
    assert not await operator_alert.notify_operator_message("c", bold=True)
    assert relayed == ["a", "b"]


# --- in the watch ----------------------------------------------------------------------------------------------------

@pytest.fixture
def levels_on(watch, monkeypatch):
    """The watch with the levels on; the partner's sends and the owner's messages recorded with their options."""
    monkeypatch.setattr(settings, "PARTNER_WATCH_PNL_LEVELS_ENABLED", True)
    monkeypatch.setattr(settings, "PARTNER_WATCH_GIVEBACK_STOP_ENABLED", False)
    partner, owner = [], []

    async def send(text, *, kind="partner_msg", reply_markup=None, **options):
        partner.append({"kind": kind, "text": text, **options})
        return partner_bot.PartnerSendResult(True, message_id=len(partner), state="acknowledged")

    async def owner_send(message, **options):
        owner.append({"text": message, **options})
        return True

    monkeypatch.setattr(partner_bot, "send_partner_result", send)
    monkeypatch.setattr(operator_alert, "notify_operator_message", owner_send)
    return partner, owner


async def _settle():
    for _ in range(5):
        tasks = list(pw._state.owner_tasks)
        if not tasks:
            return
        await asyncio.gather(*tasks)


@pytest.mark.asyncio
async def test_watch_congratulates_at_25_then_warns_back_at_10_and_tells_the_owner(levels_on, kite):
    """Starting amount Rs 7,536.70 (the fixture's opening balance): +25% is Rs 1,884."""
    partner, owner = levels_on
    await _login()
    market = _market(D(10, 0))
    await pw.watch_tick(D(9, 59, 55), market=market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), average_price=80.0), _o("102", "SELL", D(10, 5), average_price=112.0)]
    await pw.watch_tick(D(10, 5, 5), market=market)                    # +32 x 65 = +2,080 less charges: ~+27%
    await _settle()
    levels = [p for p in partner if p["kind"] == "watch_level"]
    assert [p["text"] for p in levels] == [lv.PARTNER["UP25"].text]
    assert levels[0]["sticker_after"] == "partner-confetti.webp" and levels[0]["bold"] is False
    assert [o["text"] for o in owner] == [lv.OWNER["UP25"].text] and owner[0]["bold"] is True

    kite["orders"] += [_o("103", "BUY", D(10, 10), average_price=80.0),
                       _o("104", "SELL", D(10, 15), average_price=60.0)]  # -20 x 65 = -1,300: the day ~+8%
    await pw.watch_tick(D(10, 15, 5), market=market)
    await _settle()
    levels = [p for p in partner if p["kind"] == "watch_level"]
    # +27% to ~+8% in one sale: back at 25% and at 10%; both hear the 10% one.
    assert [p["text"] for p in levels][1:] == [lv.PARTNER["DOWN10"].text]
    assert levels[1]["bold"] is True and levels[1]["sticker_after"] == "partner-fire.webp"
    assert [o["text"] for o in owner][1:] == [lv.OWNER["DOWN10"].text]
    assert owner[1]["sticker"] is None and owner[1]["bold"] is True
    keys = [row[0] for row in await _messages(settings.DB_PATH) if row[1] == "LEVEL"]
    assert keys == ["level:2026-10-23:UP25:1", "level:2026-10-23:DOWN10:1"]


@pytest.mark.asyncio
async def test_watch_tells_both_back_at_50_then_10_then_the_start(levels_on, kite):
    """Starting amount Rs 7,536.70: +50% is Rs 3,768, +10% is Rs 754, the start band Rs 377."""
    partner, owner = levels_on
    await _login()
    market = _market(D(10, 0))
    await pw.watch_tick(D(9, 59, 55), market=market)
    kite["orders"] = []
    # (buy order, sell price at a Rs 80 buy of 65): ~+55%, ~+46%, ~+9%, ~0%
    for number, price in enumerate((145.0, 70.0, 39.0, 70.0)):
        minute = 5 * number
        kite["orders"] = kite["orders"] + [
            _o(f"{201 + 2 * number}", "BUY", D(10, minute), average_price=80.0),
            _o(f"{202 + 2 * number}", "SELL", D(10, minute + 2), average_price=price)]
        await pw.watch_tick(D(10, minute + 2, 5), market=market)
        await _settle()
    levels = [p for p in partner if p["kind"] == "watch_level"]
    heard = ("UP50", "DOWN50", "DOWN10", "START")
    assert [p["text"] for p in levels] == [lv.PARTNER[n].text for n in heard]
    assert [p["sticker_after"] for p in levels] == ["partner-confetti.webp", "partner-stop.webp",
                                                    "partner-fire.webp", "partner-sigh.webp"]
    assert levels[-1]["bold"] is True and levels[-1]["sticker_emoji"] == "😔"
    assert [o["text"] for o in owner] == [lv.OWNER[n].text for n in heard]
    assert all(o["bold"] is True and o["sticker"] is None for o in owner)
    keys = [row[0] for row in await _messages(settings.DB_PATH) if row[1] == "LEVEL"]
    assert keys == [f"level:2026-10-23:{n}:1" for n in heard]


@pytest.mark.asyncio
async def test_a_restart_neither_repeats_nor_forgets_a_level(levels_on, kite):
    partner, owner = levels_on
    await _login()
    market = _market(D(10, 0))
    await pw.watch_tick(D(9, 59, 55), market=market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), average_price=80.0), _o("102", "SELL", D(10, 5), average_price=112.0)]
    await pw.watch_tick(D(10, 5, 5), market=market)
    await _settle()
    pw.reset()                                                          # a restart: memory gone, database kept
    await pw.watch_tick(D(10, 6, 5), market=market)
    await _settle()
    assert [p["text"] for p in partner if p["kind"] == "watch_level"] == [lv.PARTNER["UP25"].text]
    assert len(owner) == 1
    assert pw._state.levels is not None and pw._state.levels.told == {"UP25": 1}   # reloaded, not re-fired
    saved = json.loads(await pw._get_state(settings.DB_PATH, "pnl_levels:2026-10-23"))
    assert saved["told"] == {"UP25": 1} and saved["armed"]["UP25"] is False


@pytest.mark.asyncio
async def test_switched_off_sends_nothing(levels_on, kite, monkeypatch):
    partner, owner = levels_on
    monkeypatch.setattr(settings, "PARTNER_WATCH_PNL_LEVELS_ENABLED", False)
    await _login()
    market = _market(D(10, 0))
    await pw.watch_tick(D(9, 59, 55), market=market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), average_price=80.0), _o("102", "SELL", D(10, 5), average_price=112.0)]
    await pw.watch_tick(D(10, 5, 5), market=market)
    await _settle()
    assert not [p for p in partner if p["kind"] == "watch_level"] and owner == []


@pytest.mark.asyncio
async def test_owner_switch_keeps_only_the_partner_messages(levels_on, kite, monkeypatch):
    partner, owner = levels_on
    monkeypatch.setattr(settings, "PARTNER_WATCH_PNL_LEVELS_OWNER_ENABLED", False)
    await _login()
    market = _market(D(10, 0))
    await pw.watch_tick(D(9, 59, 55), market=market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), average_price=80.0), _o("102", "SELL", D(10, 5), average_price=112.0)]
    await pw.watch_tick(D(10, 5, 5), market=market)
    await _settle()
    assert [p["text"] for p in partner if p["kind"] == "watch_level"] == [lv.PARTNER["UP25"].text] and owner == []


# --- valuing open trades -----------------------------------------------------------------------------------------------

class _Holding:
    tradingsymbol = "NIFTY_X"
    open_qty = 65


def test_open_trades_at_bids_else_last_price_read_within_a_minute(monkeypatch):
    state = pw._State(cash=START)
    monkeypatch.setattr(pw, "_state", state)
    monkeypatch.setattr(pw, "_profit_exit_result", lambda h, price: (price - 100.0) * h.open_qty)
    now = D(11, 0)
    holding = _Holding()
    state.quotes["NIFTY_X"] = _clocked({"bids": [[110.0, 100]], "ltp": 111.0}, now)
    up, down = pw._level_values({"net": 500.0}, [holding], now)
    # _profit_mark needs the real exit result; patched above for both paths.
    assert down == 500.0 + 10.0 * 65
    stale = _clocked({"bids": [[110.0, 100]], "ltp": 104.0}, now - timedelta(seconds=40))
    state.quotes["NIFTY_X"] = stale                                     # bid too old (15 s), last price 40 s old
    up, down = pw._level_values({"net": 500.0}, [holding], now)
    assert up is None and down == 500.0 + 4.0 * 65
    state.quotes["NIFTY_X"] = _clocked({"bids": [], "ltp": 104.0}, now - timedelta(seconds=90))
    assert pw._level_values({"net": 500.0}, [holding], now) == (None, None)
    assert pw._level_values(None, [], now) == (0.0, 0.0)               # nothing closed or open yet: zero
