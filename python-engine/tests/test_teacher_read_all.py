"""TE_READ_ALL (30 Dec 2026): calls the first reading leaves unread, and posts that push never brought.
All posts here are invented in the shape of the real ones."""
from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal as D
from types import SimpleNamespace

import pytest

import teacher_daycheck as dc
import teacher_kite as tk
import teacher_observer as to
import teacher_parser as tp
import teacher_telegram as tt
import teacher_trader as tr
import teacher_userclient as reader
from teacher_parser import ENTRY, REENTRY, UNCLEAR, parse_message
from tests.test_teacher_daycheck import CH as LOG_CH, DAY as LOG_DAY, ledgers
from tests.test_teacher_trader import CALL, CH, T0, World, run

DAY = date(2026, 12, 21)
POST = "Buy Sensex 80500 pe @200\n\nTarget 220,250+\nSl 160"
TAGGED = "#ZEROHERO #22_DEC....\nNIFTY 20000 CE FROM 100\nTARGET - 120 140 160\nSL - 60"
DONE = ("expiry_missing",)


def read(text, day=DAY, read_all=True):
    return parse_message(text, day, repair_targets=True, read_all=read_all)


def values(p):
    return (p.underlying, p.strike, p.option_type, p.entry_low, p.entry_high, tuple(map(int, p.targets)), p.stop)


def is_call(p):
    return p.kind in (ENTRY, REENTRY) and set(p.reasons) <= {"expiry_missing"}


GOOD = ("SENSEX", 80500, "PE", D(200), D(200), (220, 250), D(160))


# ============================================================================= the words around a call
@pytest.mark.parametrize("text", [
    "Risky\n" + POST, POST + "\nLooking good", "#SURESHOT #DOUBLE\n" + POST, POST + "\nBuy 10% of capital",
    POST + "\nDon't do over trade", "Good morning\n" + POST, POST + "\n#Educationpurpose",
    POST.replace("Buy", "But"), POST.replace("Buy", "By"), POST.replace("Sensex", "Snesex"), POST.replace("Sensex", "Sensx"),
    POST.replace("80500 pe", "80500 pee"), POST.replace("80500", "80,500"), POST.replace("80500 pe", "80500-PE"),
    POST.replace("80500 pe", "80500 p.e"), POST.replace("80500 pe", "80500 p"), POST.replace("80500 pe", "pe 80500"),
    POST.replace("@200", "near 200"), POST.replace("@200", "above 200"), POST.replace("@200", "around 200"),
    POST.replace("Buy ", "").replace("@200", "\nAbove - 200") + "\nWait for level", POST.replace("@200", "above 200+"),
    POST.replace("Buy ", "").replace("@200", "200"), POST.replace("Target", "Trg"),
    POST.replace("Sl", "Sll"), POST.replace("Sl", "S l"), POST.replace("Sl", "Si"), POST.replace("Sl", "Stop"),
    POST.replace("Target 220,250+", "Trg 220_250"), "SENSEX 80500 PE ABV 200\nSL 160\nTGT 220/250+\nNOTE ONLY ABOVE"])
def test_the_call_is_read_whatever_is_written_around_it(text):
    p = read(text)
    assert is_call(p) and values(p) == GOOD and p.parser_version == tp.SECOND_VERSION
    old = read(text, read_all=False)
    assert not is_call(old) and "read_as" not in old.to_dict()            # off: exactly as before


@pytest.mark.parametrize("text", [POST, TAGGED, POST.replace("Buy", "Buy again"), "BUY NIFTY 20000 CE @90-95 TARGET 110 SL 70",
                                  "95\U0001f61e", "all target done", "Book profit", "Buy fresh near 100", "Avoid this trade"])
def test_what_was_read_before_is_read_the_same(text):
    assert read(text) == read(text, read_all=False)


@pytest.mark.parametrize("text,want,note", [
    (POST.replace("80500", "8050"), GOOD, "strike 8050 read as 80500"),
    (POST.replace("Sensex ", "fresh "), GOOD, "index not named, SENSEX by the strike"),
    (POST.replace("220,250", "220250"), GOOD, "target 220250 read as 220, 250"),
    (POST.replace("220,250", "120,250"), GOOD, "target 120 read as 220"),
    (POST.replace("220,250", "22,250"), GOOD, "target 22 read as 220"),
    (POST.replace("220,250", "220,2550"), GOOD, "target 2550 read as 250"),
    (POST.replace("220,250", "2202,50,300"), (*GOOD[:5], (220, 250, 300), D(160)), "target 2202 50 read as 220, 250"),
    (POST.replace("220,250", "220,25 0"), GOOD, "target 25 0 read as 250"),
    (POST.replace("220,250+", "200,220,250+"), GOOD, "target 200 left out"),
    (POST.replace("220,250+", "220,250,240+"), (*GOOD[:5], (220, 230, 240), D(160)), "target 250 read as 230"),
    (POST.replace("220,250+", "220,250,0"), GOOD, "target 0 left out"),
    (POST.replace("@200", "from 200//10"), (*GOOD[:4], D(210), (220, 250), D(160)), "price 200/10 read as 200 to 210"),
    (POST.replace("@200", "from 20//210"), (*GOOD[:4], D(210), (220, 250), D(160)), "price 20/210 read as 200 to 210"),
    (POST.replace("Buy Sensex", "#17_DEC\nBuy Sensex"), GOOD, "old date 17.12. left out, nearest expiry taken")])
def test_a_slip_in_a_number_is_put_right_only_when_one_reading_fits(text, want, note):
    p = read(text)
    assert is_call(p) and values(p) == want and note in p.read_as and p.expiry is None
    assert p.to_dict()["read_as"] == list(p.read_as)


@pytest.mark.parametrize("text", [
    POST.replace("Sl 160", ""), POST.replace("Sl 160", "Sl"), POST.replace("160", "260"), POST.replace("Sl 160", "Sl 10 point"),
    POST.replace("@200", ""), POST.replace("80500 pe", "80500"), POST.replace("Target 220,250+", "Target capital double"),
    POST.replace("80500", "80530"), "Risky\n" + POST.replace("80500", "20000"), POST.replace("80500", "805"),
    POST.replace("Buy", "Don't buy"), POST + "\nif it breaks the high", POST + "\ngiven yesterday", POST + "\nwrong strike",
    POST.replace("Target", "Target 1 done"), POST + "\ntomorrow", "Test\n" + POST, POST + "\njoin the free channel",
    POST.replace("Sensex", "Sensex Nifty"), POST + "\n80600 ce", POST.replace("@200", "@200 @150"), POST + "\nइसे मत खरीदो",
    POST.replace("Sl 160", "Sl 160 Sl 150"), "SENSEX 300 TO 370++\nTARGET 1 DONE HERE\nSL",
    POST + "\none two three four five six seven eight nine", POST + "\nमत", POST.replace("@200", "@200/205/210"),
    "Risky\n" + POST.replace("Sensex 80500", "Nifty 2050"), POST.replace("Sensex 80500", "fresh 50000")])       # several could be meant, or none
def test_what_is_not_certain_is_still_held(text):
    assert not is_call(read(text))


@pytest.mark.parametrize("text,reason", [
    (POST.replace("Sl 160", "Sl zero hero"), "no_stop_zero_hero"), (POST.replace("Sl 160", "Sl 0"), "no_stop_zero_hero"),
    ("BTST\n" + POST, "overnight_call"), (POST + "\nhold till tomorrow", "overnight_call"), (POST.replace("160", "16"), "stop_too_far")])
def test_read_and_not_for_this_trader(tmp_path, text, reason):
    """The option is known (so his follow-ups find it), nothing is bought, and the message says why in words."""
    p = read(text)
    assert reason in p.reasons and p.strike == 80500 and p.kind == ENTRY
    w = whole_reader(tmp_path)
    out = w.obs.process(event(2, text))
    assert out.decision == to.HOLD and reason in out.reasons and not w.obs.actions()
    assert tt._WHY[reason] in tt.describe(out) and reason.replace("_", " ") not in tt.describe(out)


@pytest.mark.parametrize("text", ["Buy naturalgas 300 ce @11\nTarget 14,15+\nSl 8", "Buy croudoil 8000 pe @100\nTarget 112,140+\nSl 80",
                                  "SOMESHARE 1500 PE\nAbove - 24\nTG - 28 35\nSL - 18\nWait for level"])
def test_another_market_is_named_as_such(tmp_path, text):
    p = read(text)
    assert (p.kind, p.reasons) == (UNCLEAR, ("other_market",)) and not p.has_contract
    w = whole_reader(tmp_path)
    assert "not a NIFTY or SENSEX option" in tt.describe(w.obs.process(event(2, text)))


def test_last_months_tag_is_the_nearest_expiry_and_not_next_year():
    text = TAGGED.replace("#22_DEC", "#29_DEC")
    old, new = read(text, date(2027, 1, 4), False), read(text, date(2027, 1, 4))
    assert old.expiry == date(2027, 12, 29) and new.expiry is None and values(old) == values(new) and is_call(new)
    assert read(text, date(2026, 12, 28)).expiry == date(2026, 12, 29)


# ============================================================================= reader, message, settings
def whole_reader(tmp_path, **kw):
    w = World(tmp_path, **kw)
    w.obs.policy = replace(w.obs.policy, read_all=True)
    return w


def event(mid, text, at=T0, late=2, **kw):
    return to.ChannelEvent(CH, mid, kw.pop("kind", "new"), at, at + timedelta(seconds=late), text, **kw)


def test_the_reader_and_an_edit_of_the_call_use_it(tmp_path):
    w = whole_reader(tmp_path)
    out = w.obs.process(event(2, "Risky\n" + POST.replace("220,250", "120,250").replace("Sensex", "Snesex")))
    assert out.decision == to.ENTRY_CANDIDATE and "Read as: snesex read as SENSEX; target 120 read as 220; words left out: risky" in tt.describe(out)
    same = w.obs.process(event(2, "Very risky\n" + POST.replace("Sensex", "Snesex"), T0 + timedelta(seconds=9), kind="edit", revision=5))
    assert same.reasons == ("edit_no_change",)                       # a word added: the same call
    w.obs.policy = replace(w.obs.policy, read_all=False)
    assert w.obs.process(event(3, "Risky\n" + POST.replace("80500", "80600"))).decision == to.HOLD


def test_on_unless_switched_off_in_reader_trader_and_evening_check(tmp_path, monkeypatch):
    assert not to.TeacherPolicy(channel_id=1).read_all and not tr.TraderSettings().read_all
    for text, on in ((None, True), ("on", True), ("off", False)):
        assert tr.TraderSettings.from_env({"TE_READ_ALL": text}.get).read_all is on
        got = []

        async def no_run(session, observer, chat, notify):
            got.append(observer.policy)
        monkeypatch.setattr(reader, "cmd_run", no_run)
        monkeypatch.setattr(reader.tt, "read_setting", lambda name: text if name == "TE_READ_ALL" else None)
        reader.main(["--session", str(tmp_path / "s"), "run", "--chat-id", "-5", "--db", str(tmp_path / "x.db"), "--notify", "none"])
        assert got[0].read_all is on
    for on in (True, False):
        (tmp_path / str(on)).mkdir()
        w = World(tmp_path / str(on))
        shelf = SimpleNamespace(near_tag=None)
        tr.Trader(tr.TraderSettings(read_all=on), w.trader.rules, w.store, w.ledger, bot=w.bot, instruments=shelf,
                  feed=w.trader.feed, clock=lambda: T0)
        assert shelf.near_tag is on


# ============================================================================= the expiry tag of the other index
class Shelf(tk.Instruments):
    def __init__(self, *expiries, near=True):
        self._rows, self.near_tag = {}, near
        self.list = [dict(segment="BFO-OPT", name="SENSEX", instrument_type="PE", expiry=e, strike="80500", lot_size="20",
                          tick_size="0.05", tradingsymbol=e, instrument_token="7") for e in expiries]

    async def _load(self, exchange, day):
        return self.list


@pytest.mark.parametrize("tag,day,want", [
    ("2026-12-22", "2026-12-21", "2026-12-24"),         # NIFTY's Tuesday on a SENSEX call: this Thursday
    ("2026-12-25", "2026-12-21", "2026-12-24"),         # moved by a holiday
    ("2026-12-31", "2026-12-21", "2026-12-31"),         # listed: exactly that one
    ("2026-12-29", "2026-12-21", None),                 # closer to the next one: not certain
    ("2027-03-30", "2026-12-21", None), ("2026-12-18", "2026-12-21", None)])
def test_a_tag_that_is_no_expiry_of_this_index(tag, day, want):
    ask = lambda near: run(Shelf("2026-12-24", "2026-12-31", near=near).resolve(
        "SENSEX", 80500, "PE", date.fromisoformat(tag), date.fromisoformat(day)))
    if want is None:
        with pytest.raises(LookupError):
            ask(True)
    else:
        assert ask(True).expiry.isoformat() == want
    if want != tag:
        with pytest.raises(LookupError):
            ask(False)                                   # off: refused, as before


def test_a_far_tag_is_refused_even_when_only_one_expiry_is_listed():
    with pytest.raises(LookupError):
        run(Shelf("2026-12-24").resolve("SENSEX", 80500, "PE", date(2027, 3, 30), DAY))


@pytest.mark.parametrize("tag,day,today", [("2026-12-22", "2026-12-22", False), ("2026-12-22", "2026-12-24", False),
                                           ("2026-12-24", "2026-12-24", True), (None, "2026-12-24", True), (None, "2026-12-23", False),
                                           ("2026-12-25", "2026-12-24", True)])
def test_expiry_day_is_the_day_of_the_option_and_not_of_the_tag(tmp_path, tag, day, today):
    w = World(tmp_path)
    t, row = w.trader, dict(underlying="SENSEX", strike=80500, option_type="PE", expiry=tag)
    t.rules = SimpleNamespace(expiry_only={"SENSEX"})
    t.s, t.instruments, t.day = replace(t.s, read_all=True), Shelf("2026-12-24", "2026-12-31"), date.fromisoformat(day)
    assert run(t._expires_today(row)) is today


# ============================================================================= posts that push never brought
class Channel:
    """The channel as Telegram holds it; get_messages answers as Telethon does (newest `limit`, then min_id)."""

    def __init__(self):
        self.rows, self.asked = [], []

    def post(self, mid, text, at, **kw):
        self.rows.append(SimpleNamespace(**{**dict(id=mid, chat_id=CH, date=at, message=text, edit_date=None), **kw}))
        return self.rows[-1]

    async def get_messages(self, entity, limit, min_id):
        self.asked.append(limit)
        return [m for m in sorted(self.rows, key=lambda m: -m.id)[:limit] if m.id > min_id]


def quiet(tmp_path, latest=1):
    w, ch = whole_reader(tmp_path), Channel()
    watch = reader.Watcher(w.obs)
    watch.latest_id = latest
    return w, ch, watch


def look(ch, watch, at):
    run(reader.check_latest(ch, None, CH, watch, T0, lambda: at))


def seen(w):
    return [(r["message_id"], r["kind"]) for r in w.obs.conn.execute("SELECT * FROM te_events ORDER BY event_id")]


def test_fifteen_silent_minutes_lose_nothing(tmp_path):
    """The morning of 30 December: push silent, several posts between two reads."""
    w, ch, watch = quiet(tmp_path)
    for n in range(14):
        at = T0 + timedelta(seconds=40 * n)
        ch.post(2 + 3 * n, "95", at)
        if n != 5:
            ch.post(3 + 3 * n, "97", at + timedelta(seconds=1))          # (one was deleted: a number that never comes)
        ch.post(4 + 3 * n, CALL.replace("26000", str(26000 + 100 * n)), at + timedelta(seconds=2))
        look(ch, watch, at + timedelta(seconds=5))
        assert watch.latest_id == 4 + 3 * n and not watch.missing
        assert len(w.obs.actions()) == n + 1                             # each call in time to be bought
    assert max(ch.asked) == reader.FEW and len(ch.asked) == 14           # one request each, a few posts


def test_push_that_jumps_ahead_leaves_the_numbers_between_for_the_read(tmp_path):
    w, ch, watch = quiet(tmp_path)
    for mid in range(2, 17):
        ch.post(mid, CALL if mid == 14 else "95", T0 + timedelta(seconds=mid))
    now = T0 + timedelta(minutes=10)
    ch.post(17, "120", now)
    run(watch.handle(reader.message_to_event(CH, ch.rows[-1], "new", now)))
    assert watch.missing == set(range(2, 17))
    look(ch, watch, now + timedelta(seconds=6))
    assert [m for m, _ in seen(w)] == [17, *range(2, 17)] and not watch.missing
    assert not w.obs.actions()                                           # ten minutes old: on record, never bought
    assert "stale_signal" in w.obs.call(f"{CH}:14")["reasons"]
    look(ch, watch, now + timedelta(seconds=12))
    assert len(seen(w)) == 16 and ch.asked == [15 + 1 + reader.FEW, reader.FEW]


def test_more_posts_than_one_read_asks_for(tmp_path):
    w, ch, watch = quiet(tmp_path)
    for mid in range(2, 32):
        ch.post(mid, "95", T0)
    look(ch, watch, T0 + timedelta(seconds=5))
    assert [m for m, _ in seen(w)] == list(range(22, 32)) and watch.missing == set(range(2, 22))
    look(ch, watch, T0 + timedelta(seconds=11))
    assert sorted(m for m, _ in seen(w)) == list(range(2, 32)) and not watch.missing
    for mid in range(32, 400):
        ch.post(mid, "95", T0)
    for n in range(4):
        look(ch, watch, T0 + timedelta(seconds=17 + 6 * n))
    assert not watch.missing and len(seen(w)) <= 30 + 2 * reader.PAGE    # an hour behind: only the newest, and it ends
    assert max(ch.asked) <= reader.PAGE


def test_older_than_one_page_is_given_up_and_not_asked_for_again(tmp_path):
    w, ch, watch = quiet(tmp_path)
    for mid in range(2, 161):
        ch.post(mid, "95", T0)
    run(watch.handle(reader.message_to_event(CH, ch.rows[150], "new", T0)))                      # number 152, by push
    assert watch.missing == set(range(52, 152))
    look(ch, watch, T0 + timedelta(seconds=5))                           # eight more came: 100 posts back is 61
    assert not watch.missing and sorted(m for m, _ in seen(w)) == list(range(61, 161)) and ch.asked == [reader.PAGE]


def test_a_post_edited_at_once_is_left_to_push_and_never_holds_up_the_next(tmp_path):
    w, ch, watch = quiet(tmp_path)
    ch.post(2, CALL, T0, edit_date=T0 + timedelta(seconds=2))
    ch.post(3, CALL.replace("26000", "26100"), T0 + timedelta(seconds=1))
    look(ch, watch, T0 + timedelta(seconds=5))
    assert seen(w) == [(3, "new")] and watch.missing == {2}
    run(watch.handle(to.ChannelEvent(CH, 2, "new", T0, T0 + timedelta(seconds=7), CALL)))         # push has the first text
    assert len(w.obs.actions()) == 2 and not watch.missing
    ch.post(4, CALL.replace("26000", "26200"), T0, edit_date=T0 + timedelta(seconds=2))
    look(ch, watch, T0 + timedelta(seconds=11))
    look(ch, watch, T0 + timedelta(seconds=40))                          # push never came: on record as an edit, held
    assert seen(w)[-1] == (4, "edit") and len(w.obs.actions()) == 2 and not watch.missing


def test_a_read_that_fails_or_breaks_off_is_done_again(tmp_path):
    w, ch, watch = quiet(tmp_path)
    ch.post(2, "95", T0)
    ch.post(3, CALL, T0)
    real, broken = w.obs.process, [3]

    def busy(ev):
        if ev.message_id in broken:
            broken.clear()
            raise RuntimeError("database is locked")
        return real(ev)
    w.obs.process = busy
    with pytest.raises(RuntimeError):
        look(ch, watch, T0 + timedelta(seconds=5))
    look(ch, watch, T0 + timedelta(seconds=11))
    assert seen(w) == [(2, "new"), (3, "new")] and len(w.obs.actions()) == 1


def test_a_service_post_and_push_during_the_read(tmp_path):
    w, ch, watch = quiet(tmp_path)
    ch.post(2, None, T0, action=object())
    ch.post(3, CALL, T0)
    answer = ch.get_messages

    async def racing(entity, limit, min_id):
        rows = await answer(entity, limit, min_id)
        await watch.handle(to.ChannelEvent(CH, 3, "new", T0, T0 + timedelta(seconds=1), CALL))
        await watch.handle(to.ChannelEvent(CH, 5, "new", T0, T0 + timedelta(seconds=1), "95"))
        return rows
    ch.get_messages = racing
    look(ch, watch, T0 + timedelta(seconds=5))
    assert [m for m, _ in seen(w)] == [3, 5] and watch.missing == {4} and len(w.obs.actions()) == 1
    ch.get_messages = answer
    look(ch, watch, T0 + timedelta(seconds=11))
    assert not watch.missing and len(ch.asked) == 2


# ============================================================================= the evening check
@pytest.mark.parametrize("on", [True, False])
def test_the_start_message_tells_the_evening_check(tmp_path, on):
    """The real start message, written to the log as it is said and read back."""
    class Said(Exception):
        pass

    async def say(text):
        raise Said(text)
    app = object.__new__(tr.Runtime)
    app.rules = tr.TradeRules.from_env({"TE_STRATEGY": "start_ii"}.get)
    app.s, app.partner_says, app.ensure_bot = SimpleNamespace(mode="real", read_all=on), "", lambda: None
    app.trader = SimpleNamespace(rules=app.rules, day=LOG_DAY, ensure_day=lambda day: None, say=say)
    with pytest.raises(Said) as said:
        run(app.run())
    assert (tr.READS_ALL in str(said.value)) is on
    d = dc.load_day(LOG_DAY, *ledgers(tmp_path, posts=(), extra=[("08:50:00", str(said.value))]), LOG_CH)
    assert d.read_all is on and d.strategy == "start_ii"


def test_the_evening_check_reads_a_day_as_it_was_read(tmp_path, monkeypatch):
    seen_policies, seen_settings = [], []

    class Stop(Exception):
        pass

    def observer(path, policy):
        seen_policies.append(policy.read_all)
        raise Stop
    monkeypatch.setattr(dc.to, "TeacherObserver", observer)
    for was, setting, want in ((True, "off", True), (False, "on", False), (None, "off", False), (None, None, True)):
        d = dc.Day(DAY, CH, "start_ii", D(25000), [], [], [], {}, read_all=was)
        with pytest.raises(Stop):
            run(dc.replay(d, tmp_path, tmp_path, setting={"TE_READ_ALL": setting}.get))
        assert seen_policies[-1] is want
