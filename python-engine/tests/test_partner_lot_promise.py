"""[LP01 2026-12-25] The lot promise: a buy that leaves the partner with more than 2 lots (all open options together)
sends them BROKEN PROMISE with a crying sticker and tells the owner; back at 2 or less only the owner is told.
PARTNER_WATCH_LOT_PROMISE_ENABLED switches it, on by default. Messages only."""
import asyncio
import json
from datetime import timedelta

import pytest
from PIL import Image

import operator_alert
import partner_bot
import partner_lot_promise as lp
import partner_watch as pw
from config import Settings, settings
from tests.test_partner_broker_sync import kite, partner_app  # noqa: F401
from tests.test_partner_watch import D, SYMBOL, _login, _market, _messages, _o, watch  # noqa: F401

SENSEX = "SENSEX26OCT73000CE"
LOTS = {SYMBOL: 65, SENSEX: 20}


def F(order_id, side, lots, at, symbol=SYMBOL):
    return pw.Fill(order_id=order_id, exchange="NFO", tradingsymbol=symbol, product="NRML", side=side,
                   qty=int(lots * LOTS[symbol]), price=80.0, at=at, exact=True)


def _cross(fills, carried=None, limit=2):
    return lp.crossings(fills, carried, lambda exchange, symbol: LOTS.get(symbol), limit)


def _short(found):
    return [(c.kind, c.lots, c.stretch) for c in found]


# --- the count ---------------------------------------------------------------------------------------------------------

def test_two_lots_keep_the_promise_and_three_break_it():
    assert _cross([F("1", "BUY", 2, D(10, 0))]) == []
    assert _short(_cross([F("1", "BUY", 3, D(10, 0))])) == [("OVER", 3, "1")]


def test_lots_bought_one_at_a_time_and_in_two_indices_are_added_up():
    found = _cross([F("1", "BUY", 1, D(10, 0)), F("2", "BUY", 1, D(10, 1), SENSEX), F("3", "BUY", 1, D(10, 2), SENSEX)])
    assert _short(found) == [("OVER", 3, "3")]
    assert found[0].held == ((SYMBOL, 1), (SENSEX, 2)) and found[0].at == D(10, 2)


def test_each_further_buy_over_the_limit_counts_and_the_way_back_only_at_two_or_less():
    found = _cross([F("1", "BUY", 3, D(10, 0)), F("2", "BUY", 2, D(10, 1)), F("3", "SELL", 2, D(10, 2)),
                    F("4", "SELL", 1, D(10, 3)), F("5", "SELL", 2, D(10, 4)), F("6", "BUY", 4, D(10, 5))])
    assert _short(found) == [("OVER", 3, "1"), ("OVER", 5, "1"), ("BACK", 2, "1"), ("OVER", 4, "6")]


def test_a_switch_within_one_second_is_not_both_held():
    # Fills sort a buy before a sale of the same second: counted fill by fill this would be 4 lots.
    assert _cross([F("1", "BUY", 2, D(10, 0)), F("2", "BUY", 2, D(10, 5), SENSEX), F("3", "SELL", 2, D(10, 5))]) == []
    # Bought first, sold three seconds later: 4 lots were held.
    found = _cross([F("1", "BUY", 2, D(10, 0)), F("2", "BUY", 2, D(10, 5), SENSEX), F("3", "SELL", 2, D(10, 5, 3))])
    assert _short(found) == [("OVER", 4, "2"), ("BACK", 2, "2")]


def test_lots_carried_in_count_with_todays_buys():
    carried = [{"exchange": "NFO", "tradingsymbol": SYMBOL, "product": "NRML", "overnight_quantity": 130}]
    assert _cross([], carried) == []
    assert _short(_cross([F("1", "BUY", 1, D(10, 0))], carried)) == [("OVER", 3, "1")]
    carried[0]["overnight_quantity"] = 195                               # over since yesterday: only the way back
    assert _cross([], carried) == []
    assert _short(_cross([F("1", "SELL", 1, D(10, 0))], carried)) == [("BACK", 2, lp.CARRY)]


def test_an_order_filled_in_parts_is_told_once():
    told = lp.Told(day="d")
    first = [F("1", "BUY", 3, D(10, 0))]
    over, back = lp.step(told, _cross(first), D(10, 0, 2))
    assert over.lots == 3 and back is None
    over, back = lp.step(told, _cross(first + [F("1", "BUY", 2, D(10, 0, 4))]), D(10, 0, 6))
    assert over is None and back is None


def test_unknown_lot_size_is_not_counted():
    fills = [F("1", "BUY", 3, D(10, 0))]
    assert lp.crossings(fills, None, lambda exchange, symbol: None, 2) == []


# --- what is told, and when ----------------------------------------------------------------------------------------------

def test_several_buys_in_one_read_are_one_message_with_the_latest_count():
    told = lp.Told(day="d")
    over, back = lp.step(told, _cross([F("1", "BUY", 3, D(10, 0)), F("2", "BUY", 1, D(10, 0, 2))]), D(10, 0, 5))
    assert over.lots == 4 and back is None
    assert lp.step(told, _cross([F("1", "BUY", 3, D(10, 0)), F("2", "BUY", 1, D(10, 0, 2))]), D(10, 0, 10)) == (None, None)


def test_a_missed_buy_is_told_late_only_while_it_stands():
    bought = [F("1", "BUY", 3, D(9, 30))]
    over, back = lp.step(lp.Told(day="d"), _cross(bought), D(11, 0))
    assert over is not None and back is None                             # still held an hour and a half later
    sold = bought + [F("2", "SELL", 3, D(9, 40))]
    assert lp.step(lp.Told(day="d"), _cross(sold), D(11, 0)) == (None, None)       # over and gone: old news
    over, back = lp.step(lp.Told(day="d"), _cross(sold), D(9, 34) + timedelta(minutes=1))
    assert over is not None and back is not None                         # bought at most FRESH ago
    # Told before, sold while the watch was off: the owner still hears it.
    told = lp.Told(day="d", orders=["1"], said=["1"])
    over, back = lp.step(told, _cross(sold), D(11, 0))
    assert over is None and back.lots == 0
    assert lp.step(lp.Told.from_json(json.loads(json.dumps(told.to_json()))), _cross(sold), D(11, 1)) == (None, None)


def test_texts():
    over = _cross([F("1", "BUY", 1, D(10, 0)), F("2", "BUY", 2, D(10, 5), SENSEX)])[0]
    assert lp.partner_text(over, 2) == ("You have bought more than 2 lots (3 lots). BROKEN PROMISE. 😢\n"
                                        "You promised to stay at 2 lots or less.")
    assert lp.owner_over_text(over, 2, pw._option) == (
        "Partner has bought more than 2 lots. BROKEN PROMISE.\n"
        "10:05: 3 lots held (NIFTY 22300 PE x 1, SENSEX 73000 CE x 2).")
    back = _cross([F("1", "BUY", 3, D(10, 0)), F("2", "SELL", 2, D(10, 9))])[-1]
    assert lp.owner_back_text(back, 2, pw._option) == (
        "Partner has reduced the lots and is back to 2 lots or less.\n10:09: 1 lot held (NIFTY 22300 PE x 1).")
    gone = _cross([F("1", "BUY", 3, D(10, 0)), F("2", "SELL", 3, D(10, 9))])[-1]
    assert lp.owner_back_text(gone, 2).endswith("10:09: nothing held.")


def test_the_crying_sticker_is_a_telegram_static_sticker():
    path = partner_bot.sticker_file(lp.STICKER)
    assert path is not None and path.stat().st_size < 512 * 1024
    with Image.open(path) as im:
        assert im.format == "WEBP" and max(im.size) == 512 and im.mode == "RGBA"


def test_the_switch_is_on_by_default_and_read_from_the_environment(monkeypatch):
    name = "PARTNER_WATCH_LOT_PROMISE_ENABLED"
    assert Settings.model_fields[name].default is True and Settings.model_fields["PARTNER_WATCH_LOT_PROMISE_MAX"].default == 2
    for value, expected in (("false", False), ("False", False), ("0", False), ("off", False), ("true", True), ("1", True)):
        monkeypatch.setenv(name, value)
        assert getattr(Settings(), name) is expected


# --- in the watch --------------------------------------------------------------------------------------------------------

@pytest.fixture
def promise(watch, monkeypatch):
    """The watch with the promise on; the partner's sends and the owner's messages recorded in the order they went."""
    monkeypatch.setattr(settings, "PARTNER_WATCH_LOT_PROMISE_ENABLED", True)
    monkeypatch.setattr(pw, "LOTS_OWNER_GAP_SEC", 0.0)
    partner, owner, refusals = [], [], []

    async def send(text, *, kind="partner_msg", reply_markup=None, **options):
        partner.append({"kind": kind, "text": text, **options})
        return partner_bot.PartnerSendResult(True, message_id=len(partner), state="acknowledged")

    async def owner_send(message, **options):
        if refusals:
            refusals.pop()
            return False
        owner.append({"text": message, **options})
        return True

    monkeypatch.setattr(partner_bot, "send_partner_result", send)
    monkeypatch.setattr(operator_alert, "notify_operator_message", owner_send)
    return partner, owner, refusals


async def _settle():
    for _ in range(5):
        tasks = list(pw._state.owner_tasks)
        if not tasks:
            break
        await asyncio.gather(*tasks)


def _lots(partner):
    return [p for p in partner if p["kind"] == "watch_lots"]


async def _tick(at, market):
    result = await pw.watch_tick(at, market=market)
    await _settle()
    return result


@pytest.mark.asyncio
async def test_watch_tells_both_at_three_lots_and_only_the_owner_at_two(promise, kite):
    partner, owner, _ = promise
    await _login()
    market = _market(D(10, 0))
    await _tick(D(9, 59, 55), market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), qty=130, average_price=80.0)]
    await _tick(D(10, 0, 5), market)
    assert _lots(partner) == [] and owner == []                          # 2 lots: the promise is kept
    kite["orders"] += [_o("102", "BUY", D(10, 1), qty=65, average_price=80.0)]
    await _tick(D(10, 1, 5), market)
    assert _lots(partner) == [{"kind": "watch_lots", "bold": True, "sticker_after": "partner-cry.webp", "sticker_emoji": "😢",
                               "text": "You have bought more than 2 lots (3 lots). BROKEN PROMISE. 😢\n"
                                       "You promised to stay at 2 lots or less."}]
    assert [o["text"] for o in owner] == ["Partner has bought more than 2 lots. BROKEN PROMISE.\n"
                                          "10:01: 3 lots held (NIFTY 22300 PE x 3)."]
    assert owner[0]["bold"] is True
    await _tick(D(10, 1, 10), market)
    assert len(_lots(partner)) == 1 and len(owner) == 1                  # told once
    kite["orders"] += [_o("103", "SELL", D(10, 4), qty=65, average_price=90.0)]
    await _tick(D(10, 4, 5), market)
    assert len(_lots(partner)) == 1                                      # only the owner hears the way back
    assert [o["text"] for o in owner][1:] == ["Partner has reduced the lots and is back to 2 lots or less.\n"
                                              "10:04: 2 lots held (NIFTY 22300 PE x 2)."]
    kite["orders"] += [_o("104", "BUY", D(10, 8), qty=65, average_price=80.0)]
    await _tick(D(10, 8, 5), market)
    assert len(_lots(partner)) == 2 and len(owner) == 3                  # broken again: told again
    keys = [row[0] for row in await _messages(settings.DB_PATH) if row[1] == "LOTS"]
    assert keys == ["lots:2026-10-23:102", "lots:2026-10-23:104"]


@pytest.mark.asyncio
async def test_bought_and_sold_between_two_reads_tells_both_in_order(promise, kite):
    partner, owner, refusals = promise
    await _login()
    market = _market(D(10, 0))
    await _tick(D(9, 59, 55), market)
    refusals.append(1)                                                   # the owner's first send fails: tried again
    kite["orders"] = [_o("101", "BUY", D(10, 0, 1), qty=325, average_price=80.0),
                      _o("102", "SELL", D(10, 0, 4), qty=325, average_price=81.0)]
    await _tick(D(10, 0, 5), market)
    assert len(_lots(partner)) == 1 and "(5 lots)" in _lots(partner)[0]["text"]
    assert [o["text"].split("\n")[1] for o in owner] == ["10:00: 5 lots held (NIFTY 22300 PE x 5).", "10:00: nothing held."]


@pytest.mark.asyncio
async def test_a_new_order_beside_a_later_part_of_a_told_one_is_told(promise, kite):
    await _login()
    await _tick(D(9, 59, 55), _market(D(10, 0)))
    first = [F("101", "BUY", 3, D(10, 0))]
    told = [item[0] for item in await pw._lots_items(settings.DB_PATH, "2026-10-23", first, D(10, 0, 2))]
    more = first + [F("102", "BUY", 1, D(10, 0, 4)), F("101", "BUY", 1, D(10, 0, 4))]
    told += [item[0] for item in await pw._lots_items(settings.DB_PATH, "2026-10-23", more, D(10, 0, 6))]
    await _settle()
    assert len(told) == 2 and len(set(told)) == 2                        # the same key would be dropped as already sent


@pytest.mark.asyncio
async def test_a_restart_repeats_nothing_and_still_tells_the_way_back(promise, kite):
    partner, owner, _ = promise
    await _login()
    market = _market(D(10, 0))
    await _tick(D(9, 59, 55), market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), qty=195, average_price=80.0)]
    await _tick(D(10, 0, 5), market)
    pw.reset()                                                           # memory gone, database kept
    await _tick(D(10, 20, 0), market)
    assert len(_lots(partner)) == 1 and len(owner) == 1
    pw.reset()
    kite["orders"] += [_o("102", "SELL", D(10, 25), qty=195, average_price=80.0)]
    await _tick(D(10, 45, 0), market)
    assert len(_lots(partner)) == 1 and [o["text"].split("\n")[1] for o in owner][1:] == ["10:25: nothing held."]


@pytest.mark.asyncio
async def test_switched_off_sends_nothing(promise, kite, monkeypatch):
    partner, owner, _ = promise
    monkeypatch.setattr(settings, "PARTNER_WATCH_LOT_PROMISE_ENABLED", False)
    await _login()
    market = _market(D(10, 0))
    await _tick(D(9, 59, 55), market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), qty=195, average_price=80.0)]
    await _tick(D(10, 0, 5), market)
    kite["orders"] += [_o("102", "SELL", D(10, 1), qty=195, average_price=80.0)]
    await _tick(D(10, 1, 5), market)
    assert _lots(partner) == [] and owner == []
    assert any(p["kind"] == "watch_plan" for p in partner)               # the rest of the watch goes on


@pytest.mark.asyncio
async def test_a_fault_in_it_never_stops_the_other_messages(promise, kite, monkeypatch):
    partner, owner, _ = promise

    def broken(*args):
        raise RuntimeError("boom")

    monkeypatch.setattr(lp, "crossings", broken)
    await _login()
    market = _market(D(10, 0))
    await _tick(D(9, 59, 55), market)
    kite["orders"] = [_o("101", "BUY", D(10, 0), qty=195, average_price=80.0)]
    assert (await _tick(D(10, 0, 5), market))["status"] == "COMPLETED"
    assert any(p["kind"] == "watch_plan" for p in partner) and _lots(partner) == [] and owner == []
