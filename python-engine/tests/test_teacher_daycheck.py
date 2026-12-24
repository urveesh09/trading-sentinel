"""The evening's check of the real trades against a replay (teacher_daycheck): offline, on a small made-up day."""
import asyncio
import hashlib
import json
import lzma
import sqlite3
import struct
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from types import SimpleNamespace

import pytest

from tests.test_teacher_trader import CALL, CH, EXP, IST, SYM, T0, TOKEN, to, tr
import teacher_daycheck as dc

DAY = T0.date()
STRATEGY = "pinnacle_g_stretch3_sensex_guardian"
ID = f"{CH}:1"
OFF = {}.get                                          # every setting at its default


def at(hms: str) -> datetime:
    return datetime.fromisoformat(f"{DAY.isoformat()}T{hms}").replace(tzinfo=IST)


def packet(token, ltp, bid=None, ask=None, oi=1000, qty=650):
    b = bytearray(184)
    px = lambda x: int(D(str(x)) * 100)
    struct.pack_into(">II", b, 0, token, px(ltp))
    struct.pack_into(">I", b, 48, oi)
    for i in range(5):
        struct.pack_into(">II", b, 64 + 12 * i, qty, px(bid if bid is not None else ltp) - 5 * i)
        struct.pack_into(">II", b, 124 + 12 * i, qty, px(ask if ask is not None else ltp) + 5 * i)
    return bytes(b)


def write_archive(root, ticks, complete=True):
    """[(time, token, packet)] as the recorder's archive of the day, in two files."""
    folder = root / DAY.isoformat()
    folder.mkdir(parents=True)
    chunks = []
    for n, part in enumerate((ticks[:len(ticks) // 2], ticks[len(ticks) // 2:])):
        raw = lzma.compress(b"".join(struct.pack(">qH", int(t.timestamp() * 10**6) * 1000, len(p)) + p for t, _, p in part))
        (folder / f"chunk-{n}.bin.xz").write_bytes(raw)
        chunks.append({"file": f"chunk-{n}.bin.xz", "sha256": hashlib.sha256(raw).hexdigest(), "records": len(part)})
    (folder / "manifest.json").write_text(json.dumps({"day": DAY.isoformat(), "complete": complete, "chunks": chunks}))
    row = {"exchange": "NFO", "expiry": EXP.isoformat(), "lot_size": 65, "strike": 26000.0, "tick_size": 0.05,
           "token": TOKEN, "tradingsymbol": SYM, "type": "CE", "underlying": "NIFTY"}
    index = {**row, "exchange": "NSE", "expiry": None, "lot_size": 0, "strike": 0.0, "token": 256265,
             "tradingsymbol": "NIFTY 50", "type": "INDEX"}
    (folder / "instruments.jsonl").write_text("\n".join(json.dumps(r) for r in (index, row)))
    return folder


def ticks():
    """96 at the call, 97 when it may buy, then down through its stop."""
    out = [(at("09:59:50"), TOKEN, packet(TOKEN, 95, 94.9, 95.1))]
    for n, px in enumerate([96, 97, 97, 96, 90, 80, 70, 66, 60]):
        out.append((at("10:00:02") + timedelta(seconds=5 * n), TOKEN, packet(TOKEN, px, px - .1, px)))
    return out


def ledgers(tmp_path, *, call_at="10:00:00", trade=True, extra=(), posts=((1, "new", CALL, None),)):
    """The reader's and the trader's databases as Production leaves them after such a day."""
    reader, trader = tmp_path / "reader.db", tmp_path / "trader.db"
    obs = to.TeacherObserver(str(reader), to.TeacherPolicy(channel_id=CH, store_text=True))
    for n, (mid, kind, text, reply) in enumerate(posts):
        t = at(call_at) + timedelta(seconds=n)
        obs.process(to.ChannelEvent(CH, mid, kind, t, t + timedelta(seconds=1), text, reply_to=reply))
    obs.close()
    store = tr.Store(trader)
    log = lambda t, text, call=None: store.db.execute(
        "INSERT INTO tt_journal(at,mode,call_id,text) VALUES(?,?,?,?)", (at(t).isoformat(), "real", call, text))
    log("06:49:00", "Trader started in REAL mode: it places orders. Strategy pinnacle_g_stretch3: 1 lot")
    log("08:49:00", f"Trader started in REAL mode: it places orders. Strategy {STRATEGY}: 1 lot")
    log("10:00:02", "prebuy msg=1 checks_ms=300 free=18000.55", ID)
    for row in extra:
        log(*row)
    log("18:00:00", "Trader started in REAL mode: it places orders. Strategy classic: 1 lot")
    if trade:
        contract = {"underlying": "NIFTY", "strike": 26000, "option_type": "CE", "expiry": EXP.isoformat(), "exchange": "NFO",
                    "tradingsymbol": SYM, "token": TOKEN, "lot_size": 65, "tick": "0.05"}
        snap = {"state": "CLOSED", "end_reason": "stop_raised", "entry_at": at("10:00:08").isoformat(),
                "exit_at": at("10:00:35").isoformat()}
        store.db.execute(
            "INSERT INTO tt_trades(call_id,mode,day,contract,levels,received_at,planned_qty,snap,counted,buy_attempts,"
            "sell_rounds,stop_moves,bought_qty,buy_value,buy_orders,sold_qty,sell_value,sell_orders,net,needs_recovery,"
            "updated) VALUES(?,?,?,?,'{}',?,65,?,'[]',1,1,1,65,?,1,65,?,1,?,0,'')",
            (ID, "real", DAY.isoformat(), json.dumps(contract), at("10:00:01").isoformat(), json.dumps(snap),
             str(D("97.50") * 65), str(D("65") * 65), "-2165.12"))
        store.db.execute("INSERT INTO tt_sales VALUES(?,?,?,?)", (ID, "real", DAY.isoformat(), json.dumps(
            {"took_ms": 1500, "by": "trader"})))
    store.db.close()
    return reader, trader


@pytest.fixture
def quiet(monkeypatch, tmp_path):
    monkeypatch.setattr(dc, "quiet_priority", lambda: None)
    monkeypatch.setattr(dc.tt, "read_setting", lambda name: None)
    monkeypatch.setattr(dc, "OUT", tmp_path / "out")


# ============================================================================= the recorded day
def test_the_day_is_read_as_it_was(tmp_path, quiet):
    presses = [("10:01:00", "button x pressed by Asha (Telegram id 5): not allowed"),
               ("10:01:05", "button c pressed by Asha B (Telegram id 5)"), ("10:01:05", "a line of its own", "other"),
               ("10:01:05", "Asha B chose NIFTY 26000 PE.", ID), ("10:02:00", "button k pressed by Asha B (Telegram id 5)"),
               ("10:02:00", "👍 Asha B chose Keep: x", f"{ID}/c")]
    reader, trader = ledgers(tmp_path, extra=presses)
    before = [p.read_bytes() for p in (reader, trader)]
    d = dc.load_day(DAY, reader, trader, CH)
    assert (d.strategy, d.cash, len(d.trades), len(d.events)) == (STRATEGY, D("18000.55"), 1, 1)
    assert [(p[1], p[2]) for p in d.presses] == [("c", ID), ("k", f"{ID}/c")] and d.sales[ID]["took_ms"] == 1500
    assert [p.read_bytes() for p in (reader, trader)] == before
    with pytest.raises(sqlite3.OperationalError):
        dc.read_only(trader).execute("DELETE FROM tt_trades")
    assert dc.load_day(DAY + timedelta(days=1), reader, trader, CH) is None
    old = sqlite3.connect(trader)                     # a day from before this release: no sale times yet
    old.execute("DROP TABLE tt_sales")
    old.commit()
    old.close()
    assert dc.load_day(DAY, reader, trader, CH).sales == {}


def test_the_archive_is_checked_and_read_in_order(tmp_path):
    folder = write_archive(tmp_path, ticks()[::-1][:4] + ticks()[4:])
    assert dc.archive_ready(folder) and not dc.archive_ready(tmp_path / "2020-01-01")
    rows = list(dc.records(folder, {TOKEN}))
    assert len(rows) == 10 and all(r[1] == TOKEN and len(r[2]) == 184 for r in rows)
    assert [r[0] for r in rows[:4]] == sorted(r[0] for r in rows[:4]) and list(dc.records(folder, {5})) == []
    (folder / "chunk-1.bin.xz").write_bytes(b"x")
    with pytest.raises(ValueError, match="not the file"):
        list(dc.records(folder, {TOKEN}))


# ============================================================================= the replay
def test_a_day_is_replayed_by_the_traders_own_rules_and_compared(tmp_path, quiet):
    reader, trader = ledgers(tmp_path)
    folder = write_archive(tmp_path / "ticks", ticks())
    clock = tr._time
    res = dc.check_day(dc.load_day(DAY, reader, trader, CH), folder)
    assert tr._time is clock and res["trouble"] == [] and res["strategy"] == STRATEGY
    row, = res["rows"]
    assert row["replay"]["qty"] == 65 and D(row["replay"]["buy"]) == 96                        # the ask when it decided
    assert D(row["replay"]["sell"]) == D("79.90") and row["replay"]["why"] in ("stop", "stop_raised")   # its bid at the stop
    assert D(row["buy_gap"]) == (96 - D("97.50")) * 65 and row["same_exit"]
    assert D(row["sell_gap"]) == (65 - D(row["replay"]["sell"])) * 65
    text = dc.message(res, [])
    assert "real against a replay" in text and "Real -₹2,165.12 on 1 trade" in text and "bought ₹97.50 worse" in text
    assert "1.5 s on average" in text and "Since" not in text
    assert "Since 19 Dec: 2 like-for-like" in dc.message(res, [{**res, "day": "2026-12-19"}])
    assert json.loads((tmp_path / "out" / f"{DAY}.json").read_text(encoding="utf-8")) == res


def test_messages_come_at_their_real_time_and_a_deleted_call_is_never_bought(tmp_path, quiet):
    reader, trader = ledgers(tmp_path, trade=False, posts=((1, "new", CALL, None), (1, "delete", "", None)))
    folder = write_archive(tmp_path / "ticks", [(t + timedelta(seconds=9), k, p) for t, k, p in ticks()])
    res = dc.check_day(dc.load_day(DAY, reader, trader, CH), folder)
    assert res["rows"] == [] and res["replay_net"] == "0"


def test_trades_of_one_side_only_say_why():
    side = {"what": "NIFTY 26000 CE", "qty": 65, "lots": 1, "buy": "96", "sell": "100", "net": "200", "why": "protected",
            "bought_at": at("10:00:00").isoformat(), "sold_at": at("10:05:00").isoformat()}
    d = dc.Day(DAY, CH, STRATEGY, D(25000), [], [], [
        {"call_id": "a", "bought_qty": 0, "snap": json.dumps({"end_reason": "not_enough_money"})}], {})
    res = dc.compare(d, {"trades": {"a": side, "b": side}, "not_bought": {}, "prices_used": 1, "trouble": []})
    assert [r["why"] for r in res["rows"]] == ["not bought really: not_enough_money", "not bought really: not taken as a call"]
    text = dc.message(res, [])
    assert "only in the replay, ₹200.00 (not enough money)" in text and "went the same way" not in text
    assert "had 1 errors" in dc.message({**res, "trouble": ["x"]}, [])


# ============================================================================= when it runs
def test_it_never_runs_in_market_hours_waits_for_the_ticks_and_tells_once(tmp_path, quiet, monkeypatch, capsys):
    reader, trader = ledgers(tmp_path)
    load = dc.load_day
    monkeypatch.setattr(dc, "load_day", lambda day: load(day, reader, trader, CH))
    told, now = [], [at("08:30:00")]
    monkeypatch.setattr(dc, "tell", lambda text: told.append(text) or True)
    args = SimpleNamespace(ticks=str(tmp_path / "ticks"), day=None, notify=True, wait_until="21:00")

    def go(sleep=lambda s: None):
        return dc.run(args, now=lambda: now[0], sleep=sleep)
    for t in ("08:30:00", "12:00:00", "15:49:00"):
        now[0] = at(t)
        assert go() == 0
    assert not told and "market hours" in capsys.readouterr().out
    now[0], naps = at("17:30:00"), []

    def nap(sec):
        naps.append(sec)
        now[0] += timedelta(seconds=sec)
        if len(naps) == 3:
            write_archive(tmp_path / "ticks", ticks())
    assert go(nap) == 0
    assert naps == [600] * 3 and len(told) == 1
    assert go() == 0 and len(told) == 1                                    # done already
    now[0] += timedelta(days=1)
    assert go() == 0 and len(told) == 1


def test_a_day_without_ticks_is_given_up_in_the_evening_and_caught_up_later(tmp_path, quiet, monkeypatch):
    reader, trader = ledgers(tmp_path)
    load = dc.load_day
    monkeypatch.setattr(dc, "load_day", lambda day: load(day, reader, trader, CH))
    now = [at("20:45:00")]
    args = SimpleNamespace(ticks=str(tmp_path / "ticks"), day=None, notify=False, wait_until="21:00")
    dc.run(args, now=lambda: now[0], sleep=lambda s: now.__setitem__(0, now[0] + timedelta(seconds=s)))
    assert dc.results() == [] and now[0] < at("21:20:00")
    write_archive(tmp_path / "ticks", ticks())
    now[0] = at("17:30:00") + timedelta(days=2)
    dc.run(args, now=lambda: now[0], sleep=lambda s: 1 / 0)
    assert [r["day"] for r in dc.results()] == [DAY.isoformat()]


def test_one_bad_day_does_not_stop_the_others(tmp_path, quiet, monkeypatch, capsys):
    reader, trader = ledgers(tmp_path)
    load, bad = dc.load_day, DAY - timedelta(days=3)

    def loads(day):
        if day == bad:
            raise ValueError("no trader start found")
        return load(day, reader, trader, CH)
    monkeypatch.setattr(dc, "load_day", loads)
    write_archive(tmp_path / "ticks", ticks())
    args = SimpleNamespace(ticks=str(tmp_path / "ticks"), day=None, notify=False, wait_until="21:00")
    assert dc.run(args, now=lambda: at("17:30:00"), sleep=lambda s: 1 / 0) == 1
    assert [r["day"] for r in dc.results()] == [DAY.isoformat()] and "could not be checked" in capsys.readouterr().out


def test_a_message_that_could_not_be_sent_changes_nothing(monkeypatch):
    import teacher_userclient

    async def fails(text):
        raise RuntimeError("https://secret")
    monkeypatch.setattr(teacher_userclient, "owner_notifier", lambda: fails)
    assert dc.tell("x") is False
    monkeypatch.setattr(teacher_userclient, "owner_notifier", lambda: None)
    assert dc.tell("x") is False
