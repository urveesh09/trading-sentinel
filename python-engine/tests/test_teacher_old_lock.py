"""Start_II_Old_Lock (30 Dec 2026): the evening check also trades the day on paper without the close-T1 lock."""
import asyncio
import json
from decimal import Decimal as D
from types import SimpleNamespace

import pytest

import teacher_daycheck as dc
import teacher_trader as tr
from teacher_trade import START_II, START_III, TradeRules
from tests.test_teacher_daycheck import CH, DAY, at, ledgers, quiet, write_archive  # noqa: F401
from tests.test_teacher_extra import a_day

CLOSE = "BUY NIFTY 26000 CE 22 DEC @95 TARGET 102/130 SL 80"              # 6 points above the 96 it is bought at
FAR = "BUY NIFTY 26000 CE 22 DEC @95 TARGET 110/130 SL 80"
BACK = [98, 102, 106, 110, 103, 100, 98, 90]                              # up 14 and all the way back
m = lambda x: dc.money(D(x))


def started(strategy, lock, when="08:50:00"):
    """The trader's own start message, as far as the evening check reads it."""
    closer = f", {tr.CLOSER} 7 points away." if lock else "."
    return when, f"Trader started in REAL mode: it places orders. Strategy {strategy}: 1 lot. Roomier NIFTY profit lock: ON{closer}"


def a_real_day(tmp_path, *starts, call=CLOSE, prices=BACK):
    reader, trader = ledgers(tmp_path, posts=((1, "new", call, None),), trade=False, extra=starts)
    d = dc.load_day(DAY, reader, trader, CH)
    d.cash = D(30000)
    return d, write_archive(tmp_path / "ticks", a_day(prices))


def test_the_start_message_says_which_lock_the_day_had(tmp_path):
    for n, (starts, lock) in enumerate((
            ([started(START_II, True)], True), ([started(START_II, False)], False),
            ([started(START_II, False), started(START_II, True, "08:55:00")], True),
            ([started(START_II, True), started(START_II, False, "08:55:00")], False),
            ([started(START_II, False), started(START_II, True, "16:40:00")], False))):      # released after the close
        (tmp_path / str(n)).mkdir()
        d = dc.load_day(DAY, *ledgers(tmp_path / str(n), posts=(), extra=starts), CH)
        assert d.strategy == START_II and d.close_t1 is lock
        for setting in ({}, {"TE_CLOSE_T1_LOCK": "off"}, {"TE_CLOSE_T1_LOCK": "on"}):
            assert (dc.day_rules(d, setting.get).close_t1 is not None) is lock, "the day decides, not today's setting"
    d.close_t1 = None                                                                         # (not known: the setting)
    assert dc.day_rules(d, {}.get).close_t1 == 7 and dc.day_rules(d, {"TE_CLOSE_T1_LOCK": "off"}.get).close_t1 is None


@pytest.mark.parametrize("strategy,setting,lock", [
    (START_II, {}, True), (START_III, {}, True), (START_II, {"TE_CLOSE_T1_LOCK": "off"}, False), (START_II, {"TE_NIFTY_ROOM": "off"}, False)])
def test_the_live_traders_own_words_are_understood(tmp_path, strategy, setting, lock):
    """The real start message, written to the log as it is said and read back."""
    class Said(Exception):
        pass

    async def say(text):
        raise Said(text)
    app = object.__new__(tr.Runtime)
    app.rules, app.s, app.partner_says = TradeRules.from_env({"TE_STRATEGY": strategy, **setting}.get), SimpleNamespace(mode="real", read_all=True), ""
    app.ensure_bot = lambda: None
    app.trader = SimpleNamespace(rules=app.rules, day=DAY, ensure_day=lambda day: None, say=say)
    with pytest.raises(Said) as said:
        asyncio.run(app.run())
    text = str(said.value)
    assert ("Roomier NIFTY profit lock: ON, closer when T1 is under 7 points away." in text) is lock
    d = dc.load_day(DAY, *ledgers(tmp_path, posts=(), extra=[("08:50:00", text)]), CH)
    assert (d.strategy, d.close_t1) == (strategy, lock)


@pytest.mark.parametrize("real", [START_II, START_III])
def test_the_old_lock_trades_the_same_day_on_paper(tmp_path, quiet, real):  # noqa: F811
    d, folder = a_real_day(tmp_path, started(real, True))
    res = dc.check_day(d, folder)
    assert res["trouble"] == [] and res["strategy"] == real and res["old_lock"]["strategy"] == real + "_old_lock"
    new, (old,) = res["rows"][0]["replay"], res["old_lock"]["trades"]
    assert (new["lots"], new["buy"], new["bought_at"]) == (old["lots"], old["buy"], old["bought_at"])
    assert D(new["sell"]) == D("102.90") and D(old["sell"]) < D(new["sell"]) and new["sold_at"] < old["sold_at"]
    assert D(res["old_lock"]["net"]) == D(old["net"]) < D(res["replay_net"])
    other, = res["beside"]["trades"]
    assert other["sell"] == new["sell"], "the strategy beside has the lock of the day too"
    name, text = dc.NAMES[real], dc.message(res, [])
    assert (f"🧪 {name}_Old_Lock on paper (no real money): 1 NIFTY trade (lots {old['lots']}), 1 won. "
            f"{name}_Old_Lock {m(old['net'])}, {name} {m(new['net'])} at the same prices.") in text
    assert text.count("_Old_Lock on paper") == 1 and text.count(f"🧪 {dc.NAMES[dc.BESIDE[real]]} on paper") == 1
    assert json.loads((dc.OUT / f"{DAY}.json").read_text(encoding="utf-8")) == res


def test_the_old_lock_is_the_strategy_before(tmp_path, quiet):  # noqa: F811
    """The paper run of a day with the new lock is the replay of the same day had it been traded with the old one."""
    a, folder = a_real_day(tmp_path, started(START_II, True))
    now = dc.check_day(a, folder)
    a.close_t1, a.lock_at = False, "0.8"
    before = dc.check_day(a, folder)
    assert "old_lock" not in before and "Old_Lock" not in dc.message(before, [])
    assert before["rows"][0]["replay"] == now["old_lock"]["trades"][0] and before["replay_net"] == now["old_lock"]["net"]
    assert dc.day_rules(a, {}.get) == TradeRules.from_env({"TE_STRATEGY": START_II, "TE_CLOSE_T1_LOCK": "off", "TE_OTHER_DAYS_LOCK": "off",
                                                           "TE_NIFTY_LOCK_AT": "0.8", "TE_WALLET_PART": "off"}.get)


def test_a_far_first_target_goes_the_same_way(tmp_path, quiet):  # noqa: F811
    d, folder = a_real_day(tmp_path, started(START_II, True), call=FAR, prices=[98, 104, 109, 110, 118, 112, 100, 90])
    res = dc.check_day(d, folder)
    assert res["old_lock"]["trades"] == [res["rows"][0]["replay"]] and res["old_lock"]["net"] == res["replay_net"]


def test_both_are_counted_since_they_run_together(tmp_path, quiet):  # noqa: F811
    d, folder = a_real_day(tmp_path, started(START_II, True))
    res = dc.check_day(d, folder)
    mixed = {**res, "day": "2026-12-18", "replay_net": "-100.00", "old_lock": {**res["old_lock"], "net": "-150.00"}}
    without = {k: v for k, v in res.items() if k != "old_lock"}
    earlier = [mixed, {**without, "day": "2026-12-14"}, {**res, "day": "2026-12-15", "strategy": START_III},
               {**res, "day": "2026-12-16", "old_lock": {"failed": "X", "strategy": "start_ii_old_lock"}}]
    old, new = D(res["old_lock"]["net"]), D(res["replay_net"])
    assert (f"Since 18 Dec (2 days): Start_II_Old_Lock {m(old - 150)}, Start_II {m(new - 100)}. "
            f"Worst day: Start_II_Old_Lock {m(-150)}, Start_II {m(-100)}.") in dc.message(res, earlier)


def test_a_failure_costs_only_its_own_line(tmp_path, quiet, monkeypatch):  # noqa: F811
    d, folder = a_real_day(tmp_path, started(START_II, True))
    good = dc.replay

    async def bad(day, *a, **k):
        if day.close_t1 is False and day.strategy == START_II:
            raise RuntimeError("x")
        return await good(day, *a, **k)
    monkeypatch.setattr(dc, "replay", bad)
    res = dc.check_day(d, folder)
    assert res["old_lock"] == {"failed": "RuntimeError", "strategy": "start_ii_old_lock"}
    assert res["rows"][0]["replay"]["net"] and res["beside"]["trades"]
    assert "Start_II_Old_Lock on paper: today's result could not be made (RuntimeError)." in dc.message(res, [])
