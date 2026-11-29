"""Prompt-fill re-test of SENSEX CROSS, E03.2 and P21. Method: PLAN.md.

    python -B promptfill.py freeze             # commit freeze.json before run
    python -B promptfill.py run                # scores once; never overwrites a book
    python -B promptfill.py report <new.json>  # summaries, diagnostics, verdicts
"""
from collections import Counter
from dataclasses import asdict, replace
from pathlib import Path
import platform
import sys

import numpy as np

import cross_open as O
import money606 as MONEY
import benchmark as EN584
import intent44 as I
import policies15
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules, simulate
from docs.research.simulation.expiry_replay.bars import BarTape
from docs.research.simulation.expiry_replay.engine import Settings
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

S = O.cross608.S
HERE = Path(__file__).resolve().parent
SIM = HERE.parent
ENGINE = SIM / "expiry_replay"
BOOKS = HERE / "_local" / "books"
FREEZE = HERE / "freeze.json"

TICKS = (1, 10, 20, 40)
LANES = ("PROMPT", "HARD_CEILING")
SIDES = ("CHOSEN", "OPPOSITE")
ARMS = dict(SENSEX=("CROSS", "E032", "P21"), NIFTY=("E032", "P21"))
SOURCE = dict(E032="E03.2_RAW", P21="P21_ARCHIVED_THESIS")
PASS_TICKS = 20
SETTINGS = Settings(0, ttl=60)
LATE_KEY = "0.25|1|0|0"


def rules(ticks):
    return BarRules(60, ticks, fill_at_decision_open=True)


def widened(enter, extra):
    """PROMPT lane: the 8% ceiling is judged at one tick; further stress is paid, not filtered."""
    def wrapped(view):
        intent = enter(view)
        return None if intent is None else replace(intent, limit=intent.limit + extra * view.tick)
    return wrapped


def score(tape, enter, lane, ticks):
    if lane == "PROMPT":
        enter = widened(enter, ticks - 1)
    book = simulate(tape, SETTINGS, rules(ticks), enter, period=60)
    audit_bars(tape, SETTINGS, rules(ticks), book)
    for order in book["orders"]:
        meta = tape.options[order["token"]]
        order["contract"] = f"{meta['strike']:g}-{meta['type']}"
    return book


def cross_cues():
    """The 121 no-limit cues, recomputed by cross_open and equal to EN608's frozen list."""
    frozen = S.read(O.STUDY / "EN608-counts.json")["sessions"]
    config = I.parent.config("LEASE", type("T", (), {"und": "SENSEX"})())
    out = {}
    for tape, _, _ in S.M.panels("SENSEX"):
        base = policies15.base(config, tape)
        events = O.events(tape, base.settings, S.M.data8.L7.L4.spec_of(tape))
        if events != frozen["SENSEX-" + tape.day]["profiles_by_fee"]["0"]["CROSS_OPEN"]:
            raise AssertionError("CROSS cues differ from the frozen list " + tape.day)
        out[tape.day] = events
    if (len(out), sum(map(len, out.values())), sum(map(bool, out.values()))) != (63, 121, 57):
        raise AssertionError("Expected 121 cues on 57 of 63 SENSEX dates")
    return out


def e_spec(index, day, counts, coverage):
    return EN584.dated_spec(index, day, coverage[index][day],
                            EN584.LOCAL / "benchmark-minute" / f"{index}-{day}.sqlite",
                            counts[index]["sessions"][day]["database_sha256"])


def arm_entry(arm, side, tape, events, clocks):
    if arm == "CROSS":
        profile = "CROSS_OPEN" if side == "CHOSEN" else "CROSS_OPPOSITE"
        session = dict(index="SENSEX", profiles_by_fee={"0": {"CROSS_OPEN": events}})
        return MONEY.entry(tape, profile, MONEY.rows_for(session, profile, 0))
    cues = clocks[SOURCE[arm]]
    if side == "OPPOSITE":
        cues = [(clock, -direction) for clock, direction in cues]
    return EN584.policy(tape, SOURCE[arm], cues)


def day_books(index, day, events, counts, coverage):
    S.admitted(index, day)
    clocks = counts[index]["sessions"][day]["clocks"]
    tapes = dict(CROSS=S.make_tape(index, day) if index == "SENSEX" else None)
    tapes["E032"] = tapes["P21"] = BarTape(e_spec(index, day, counts, coverage))
    if index == "SENSEX":
        a, b = tapes["CROSS"].spec, tapes["E032"].spec
        if (a.calendar, a.tariff, a.tick_paise, a.availability_lag) != (
                b.calendar, b.tariff, b.tick_paise, b.availability_lag):
            raise AssertionError("The two SENSEX studies date this session differently " + day)
    books = {}
    for arm in ARMS[index]:
        for side in SIDES:
            for lane in LANES:
                for ticks in TICKS:
                    enter = arm_entry(arm, side, tapes[arm], events.get(day), clocks)
                    books[f"{arm}|{side}|{lane}|{ticks}"] = score(tapes[arm], enter, lane, ticks)
    return books


def inputs():
    files = [HERE / n for n in ("PLAN.md", "README.md", "cross_open.py", "check_open.py", "promptfill.py",
                                "recompute_pf.py", "second_check.py", "cue_check.py", "cue-check.json",
                                "parity_off.py", "parity-off.json", "test_promptfill.py")]
    files += [O.STUDY / n for n in ("cross608.py", "money606.py", "study604.py", "EN608-counts.json",
                                    "check-cross.json")]
    files += [EN584.HERE / "benchmark.py", EN584.HERE / "benchmark-counts.json", EN584.COVERAGE]
    files += sorted(p for p in ENGINE.glob("*.py") if not p.name.startswith("test_"))
    files += [ENGINE / "protected-sessions.json"]
    return files


def binding():
    return dict(kind="Prompt-fill re-test, exposed expiry afternoons, one lot, separate daily books",
                files={p.relative_to(SIM).as_posix(): digest(p) for p in inputs()},
                ticks=list(TICKS), lanes=list(LANES), sides=list(SIDES),
                arms={k: list(v) for k, v in ARMS.items()}, settings=asdict(SETTINGS),
                verdict=dict(lane="PROMPT", side="CHOSEN", ticks=PASS_TICKS, minimum_dates=3, minimum_trades=10,
                             rule="net>0, each calendar year of the panel net>0, net without best two days>0"),
                python=platform.python_version(), numpy=np.__version__)


def run():
    committed(FREEZE)
    if read(FREEZE) != binding():
        raise ValueError("Frozen inputs or method differ")
    signature = digest(FREEZE)
    events = cross_cues()
    counts = read(EN584.HERE / "benchmark-counts.json")
    coverage = read(EN584.COVERAGE)["days"]
    BOOKS.mkdir(parents=True, exist_ok=True)
    for index in ARMS:
        for day in sorted(counts[index]["sessions"]):
            out = BOOKS / f"{index}-{day}.json"
            if out.exists():
                if read(out)["freeze_sha256"] != signature:
                    raise FileExistsError("A book from another freeze exists: " + out.name)
                continue
            write_new(out, dict(index=index, day=day, freeze_sha256=signature,
                                books=day_books(index, day, events if index == "SENSEX" else {}, counts, coverage)))
        print("scored", index, flush=True)


def trades_of(book):
    """One row per funded lot. An unsold lot is counted as a total loss of its cost."""
    sells = {o["key"]: o for o in book["orders"] if o["side"] == "SELL"}
    rows = []
    for buy in (o for o in book["orders"] if o["side"] == "BUY"):
        sale = sells.get(buy["key"])
        cost = buy["premium"] + buy["fees"]
        rows.append(dict(buy=buy, sell=sale, net=(sale["premium"] - sale["fees"] if sale else 0) - cost,
                         gross=(sale["premium"] if sale else 0) - buy["premium"],
                         fees=buy["fees"] + (sale["fees"] if sale else 0)))
    unsold = sum(r["buy"]["premium"] + r["buy"]["fees"] for r in rows if r["sell"] is None)
    if sum(r["net"] for r in rows) != book["realized_net"] - unsold:
        raise AssertionError("Trade rows do not reconcile with the account")
    return rows


def totals(daily, years):
    """Figures from {day: [trade rows]}; money is paise, each day a separate account."""
    nets = {day: sum(r["net"] for r in rows) for day, rows in daily.items()}
    # The two highest-net dates of the whole panel; a no-trade date counts as zero.
    best = sorted(nets, key=lambda d: (-nets[d], d))[:2]
    flat = [r for rows in daily.values() for r in rows]
    return dict(trades=len(flat), funded_dates=sum(bool(r) for r in daily.values()),
                winners=sum(r["net"] > 0 for r in flat),
                gross=sum(r["gross"] for r in flat), fees=sum(r["fees"] for r in flat), net=sum(nets.values()),
                unsold=sum(r["sell"] is None for r in flat),
                by_year={y: dict(trades=sum(len(r) for d, r in daily.items() if d[:4] == y),
                                 net=sum(v for d, v in nets.items() if d[:4] == y)) for y in years},
                best_two={d: nets[d] for d in best},
                net_without_best_two=sum(nets.values()) - sum(nets[d] for d in best),
                worst_day=min(nets.values()), positive_dates=sum(v > 0 for v in nets.values()),
                negative_dates=sum(v < 0 for v in nets.values()))


def verdict(row):
    if row["funded_dates"] < 3 or row["trades"] < 10:
        return dict(verdict="UNDERPOWERED", trades=row["trades"], funded_dates=row["funded_dates"])
    checks = dict(net_positive=row["net"] > 0,
                  every_year_positive=all(y["net"] > 0 for y in row["by_year"].values()),
                  without_best_two_positive=row["net_without_best_two"] > 0)
    return dict(verdict="PASS" if all(checks.values()) else "FAIL", checks=checks)


def summarize(books, years):
    out = totals({day: trades_of(book) for day, book in books.items()}, years)
    out["buy_intents"] = sum(len(b["trace"]) for b in books.values())
    refused = Counter()
    lag = dict(BUY=Counter(), SELL=Counter())
    exits = Counter()
    for book in books.values():
        refused.update(book["attempts"])
        for order in book["orders"]:
            lag[order["side"]][str(order["proxy_open"] - order["decision"])] += 1
            if order["side"] == "SELL":
                exits[order["reason"]] += 1
    out.update(refused=dict(refused), exits=dict(exits), fill_lag_seconds={k: dict(v) for k, v in lag.items()},
               peak_risk=max(b["risk_peak"] for b in books.values()))
    return out


def repriced(trade, extra_paise, tariff):
    """The same trade with `extra_paise` per unit worse on both sides; timing unchanged."""
    buy, sale = trade["buy"], trade["sell"]
    paid = buy["premium"] + extra_paise * buy["units"]
    cost = paid + tariff.all(paid, True)
    if sale is None:
        return -cost
    got = max(sale["premium"] - extra_paise * sale["units"], 0)
    return got - tariff.all(got, False) - cost


def fixed_path(books, tariffs, tick_paise, years):
    """Diagnostic: the 1-tick trades repriced at N ticks, so only cost changes."""
    daily = {day: trades_of(book) for day, book in books.items()}

    def at(ticks):
        return {day: sum(repriced(t, (ticks - 1) * tick_paise[day], tariffs[day]) for t in rows)
                for day, rows in daily.items()}

    if any(at(1)[day] != sum(t["net"] for t in rows) for day, rows in daily.items()):
        raise AssertionError("Repricing at one tick does not reproduce the book")
    out = {}
    for ticks in TICKS:
        nets = at(ticks)
        out[str(ticks)] = dict(net=sum(nets.values()),
                               by_year={y: sum(v for d, v in nets.items() if d[:4] == y) for y in years},
                               net_without_best_two=sum(nets.values()) - sum(sorted(nets.values())[-2:]))
    positive = [n for n in range(1, 201) if sum(at(n).values()) > 0]
    out["largest_whole_ticks_with_positive_total"] = max(positive, default=None)
    return out


def late_versus_prompt(late_books, prompt_books, tick_paise):
    """Same cue and contract funded both ways (1 tick): what waiting a minute changed."""
    matched, price, late_net, prompt_net = 0, [], 0, 0
    for day, book in late_books.items():
        prompt = {(t["buy"]["decision"], t["buy"]["token"]): t for t in trades_of(prompt_books[day])}
        for trade in trades_of(book):
            other = prompt.get((trade["buy"]["decision"], trade["buy"]["token"]))
            if other is None:
                continue
            matched += 1
            price.append((trade["buy"]["premium"] - other["buy"]["premium"]) / trade["buy"]["units"] / tick_paise[day])
            late_net += trade["net"]
            prompt_net += other["net"]
    everything = [t for b in late_books.values() for t in trades_of(b)]
    return dict(saved_late_trades=len(everything), saved_late_net=sum(t["net"] for t in everything),
                matched=matched, matched_late_net=late_net, matched_prompt_net=prompt_net,
                late_buy_cheaper=sum(p < 0 for p in price), late_buy_dearer=sum(p > 0 for p in price),
                late_minus_prompt_buy_ticks=dict(mean=float(np.mean(price)), median=float(np.median(price)))
                if price else None)


def report(target):
    signature = digest(FREEZE)
    counts = read(EN584.HERE / "benchmark-counts.json")
    coverage = read(EN584.COVERAGE)["days"]
    stored, hashes = {}, {}
    for index in ARMS:
        for day in sorted(counts[index]["sessions"]):
            path = BOOKS / f"{index}-{day}.json"
            value = read(path)
            if value["freeze_sha256"] != signature:
                raise ValueError("Book from another freeze " + path.name)
            stored.setdefault(index, {})[day] = value["books"]
            hashes[path.name] = digest(path)
    cue_status = {(r["index"], r["day"], r["clock"]): r["status"]
                  for r in read(HERE / "cue-check.json")["cues"] if r["source"] == SOURCE["P21"]}
    summaries, verdicts, paths, late, split = {}, {}, {}, {}, {}
    for index, arms in ARMS.items():
        days = sorted(stored[index])
        years = sorted({d[:4] for d in days})
        specs = {d: e_spec(index, d, counts, coverage) for d in days}
        tariffs = {d: s.tariff for d, s in specs.items()}
        ticks_by_day = {d: s.tick_paise for d, s in specs.items()}
        for arm in arms:
            name = f"{arm}|{index}"
            for side in SIDES:
                for lane in LANES:
                    for ticks in TICKS:
                        books = {d: stored[index][d][f"{arm}|{side}|{lane}|{ticks}"] for d in days}
                        summaries[f"{name}|{side}|{lane}|{ticks}"] = summarize(books, years)
                one = {d: stored[index][d][f"{arm}|{side}|PROMPT|1"] for d in days}
                if one != {d: stored[index][d][f"{arm}|{side}|HARD_CEILING|1"] for d in days}:
                    raise AssertionError("At one tick the two lanes must be identical " + name)
                paths[f"{name}|{side}"] = fixed_path(one, tariffs, ticks_by_day, years)
                if arm == "CROSS":
                    saved, key = MONEY.BOOKS, "CROSS_OPEN" if side == "CHOSEN" else "CROSS_OPPOSITE"
                    old = {d: S.read(saved / f"SENSEX-{d}.json")["books"][f"{key}|{LATE_KEY}"] for d in days}
                    late[f"{name}|{side}"] = late_versus_prompt(old, one, ticks_by_day)
                elif index == "NIFTY" and side == "CHOSEN":
                    old = {d: read(EN584.LOCAL / "benchmark-books" / f"NIFTY-{d}.json")["books"]
                           [f"{SOURCE[arm]}|{LATE_KEY}|0"] for d in days}
                    late[f"{name}|{side}"] = late_versus_prompt(old, one, ticks_by_day)
            verdicts[name] = verdict(summaries[f"{name}|CHOSEN|PROMPT|{PASS_TICKS}"])
            verdicts[name]["hard_ceiling_lane_would_give"] = verdict(
                summaries[f"{name}|CHOSEN|HARD_CEILING|{PASS_TICKS}"])["verdict"]
        if "P21" in arms:
            for ticks in TICKS:
                part = {}
                for day in days:
                    for trade in trades_of(stored[index][day][f"P21|CHOSEN|PROMPT|{ticks}"]):
                        status = cue_status[(index, day, trade["buy"]["decision"])]
                        cell = part.setdefault(status, dict(trades=0, net=0))
                        cell["trades"] += 1
                        cell["net"] += trade["net"]
                split[f"P21|{index}|{ticks}"] = part
    value = dict(freeze_sha256=signature, summaries=summaries, verdicts=verdicts, fixed_path=paths,
                 late_versus_prompt=late, p21_by_cue_timing_check=split, book_hashes=hashes,
                 units="paise; sums of separate one-day books", timing_note=
                 "The filled open is the first trade of the minute and can precede a real order's arrival")
    write_new(HERE / target, value)
    for name, row in verdicts.items():
        print(name, row)


if __name__ == "__main__":
    task = sys.argv[1]
    if task == "freeze":
        write_new(FREEZE, binding())
    elif task == "run":
        run()
    elif task == "report":
        report(sys.argv[2])
    else:
        raise ValueError(task)
