"""EN598 coverage completion: 2026 NIFTY option bars before 12:00 from the existing 1 s snapshots.

The frozen EN598 morning run used EN584's minute snapshots, whose 2026 option bars
start at 12:00. EN564's sealed 1 s snapshots hold the same dates from the open.
This stage was added AFTER the original result was seen; the signals, picker,
fills, exits, wallet and decision rules are unchanged. The parity limits below
were committed before the first comparison.

    python -B coverage598.py parity <new.json>   overlap comparison from 12:00; no price result
    python -B coverage598.py build               minute snapshots with the earlier bars added
    python -B coverage598.py freeze              once, after parity is committed
    python -B coverage598.py run <new.json>      prices only what the committed freeze lists
"""
from collections import Counter
from contextlib import closing
from dataclasses import replace
import platform
import shutil
import sqlite3
import sys

import numpy as np

import common594 as C
import entries594 as E
import benchmark as B
import recompute594 as R
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules, simulate
from docs.research.simulation.expiry_replay.bars import BarTape
from docs.research.simulation.expiry_replay.engine import Settings
from docs.research.simulation.expiry_replay.evidence import File
from docs.research.simulation.expiry_replay.workflow import committed

NATIVE = C.SIM / "2026-11-28-expiry-en564"
FOLDER = C.LOCAL / "morning-completed"
PARITY, FREEZE = C.HERE / "morning-coverage-parity.json", C.HERE / "morning-coverage-freeze.json"
# Limits over contract-minutes that start 12:00-15:29, per date.
MIN_OPEN_EQUAL = .99
MIN_CLOSE_EQUAL = .99
MAX_ONE_SIDED = .01
NOON = "12:00:00"


def dates():
    """Admitted 2026 NIFTY dates whose EN584 option bars start at 12:00."""
    counts = C.read(E.COUNTS)["indices"]["NIFTY"]["sessions"]
    out = [d for d, v in counts.items() if v.get("option_hours") == "FROM_1200"]
    for day in out:
        if C.protected("NIFTY", day):
            raise PermissionError(f"Protected date: {day}")
    return out, counts


def original_path(day):
    return C.EN584 / "_local" / "benchmark-minute" / f"NIFTY-{day}.sqlite"


def native_path(day, register):
    manifest = NATIVE / "_local" / "sessions" / f"NIFTY-{day}.json"
    File(manifest, register[f"NIFTY-{day}"]).verify()
    meta = C.read(manifest)
    path = manifest.parent / meta["database"]["path"]
    File(path, meta["database"]["sha256"]).verify()
    return path


def minute_from_seconds(path, day):
    """{(strike, side, 'HH:MM'): (open, high, low, close, volume)} from positive, ordered 1 s option rows."""
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as conn:
        rows = conn.execute(
            "select strike, opt, datetime, open, high, low, close, volume from candles where kind='option'"
            " and underlying='NIFTY' and expiry=? and interval='1second' and substr(datetime,1,10)=?"
            " order by strike, opt, datetime", (day, day)).fetchall()
    bars = {}
    for strike, side, stamp, opened, high, low, close, volume in rows:
        if not (all(v is not None and v > 0 for v in (opened, high, low, close))
                and low <= min(opened, close) <= max(opened, close) <= high):
            continue
        key = (float(strike), side, stamp[11:16])
        if key not in bars:
            bars[key] = [opened, high, low, close, volume or 0]
        else:
            bar = bars[key]
            bar[1], bar[2], bar[3], bar[4] = max(bar[1], high), min(bar[2], low), close, bar[4] + (volume or 0)
    return {k: tuple(v) for k, v in bars.items()}


def vendor_minutes(day):
    with closing(sqlite3.connect(original_path(day).resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as conn:
        rows = conn.execute(
            "select strike, opt, substr(datetime,12,5), open, high, low, close, volume from candles"
            " where kind='option' and underlying='NIFTY' and expiry=? and interval='1minute'"
            " and substr(datetime,1,10)=?", (day, day)).fetchall()
    return {(float(r[0]), r[1], r[2]): tuple(r[3:]) for r in rows}


def parity():
    days, _ = dates()
    register = C.read(NATIVE / "session-index.json")
    out = {}
    for day in days:
        rebuilt, vendor = minute_from_seconds(native_path(day, register), day), vendor_minutes(day)
        later = lambda book: {k for k in book if "12:00" <= k[2] <= "15:29"}
        ours, theirs = later(rebuilt), later(vendor)
        both = ours & theirs
        count = Counter(vendor=len(theirs), rebuilt=len(ours), both=len(both))
        for key in both:
            a, b = rebuilt[key], vendor[key]
            count["open_equal"] += abs(a[0] - b[0]) <= 1e-9
            count["close_equal"] += abs(a[3] - b[3]) <= 1e-9
            count["ohlc_equal"] += bool(np.allclose(a[:4], b[:4], rtol=0, atol=1e-9))
            count["traded_flag_equal"] += (a[4] > 0) == ((b[4] or 0) > 0)
        strikes = lambda keys: {(k[0], k[1]) for k in keys}
        count["contracts_vendor_only"] = len(strikes(theirs) - strikes(ours))
        shares = dict(open_equal=count["open_equal"] / max(1, count["both"]),
                      close_equal=count["close_equal"] / max(1, count["both"]),
                      vendor_only=(count["vendor"] - count["both"]) / max(1, count["vendor"]),
                      rebuilt_only=(count["rebuilt"] - count["both"]) / max(1, count["rebuilt"]))
        admitted = (shares["open_equal"] >= MIN_OPEN_EQUAL and shares["close_equal"] >= MIN_CLOSE_EQUAL
                    and shares["vendor_only"] <= MAX_ONE_SIDED and shares["rebuilt_only"] <= MAX_ONE_SIDED)
        out[day] = dict(counts=dict(count), shares=shares, admitted=admitted,
                        rebuilt_minutes_before_noon=len({k[2] for k in rebuilt if k[2] < "12:00"}))
    return dict(family="EN598", stage="coverage completion parity from 12:00; no price result",
                limits=dict(open_equal=MIN_OPEN_EQUAL, close_equal=MIN_CLOSE_EQUAL, one_sided=MAX_ONE_SIDED),
                dates=out, admitted=sum(v["admitted"] for v in out.values()))


def build():
    receipt = C.read(PARITY)
    register = C.read(NATIVE / "session-index.json")
    _, counts = dates()
    FOLDER.mkdir(parents=True, exist_ok=True)
    made = {}
    for day, entry in receipt["dates"].items():
        if not entry["admitted"]:
            continue
        source = original_path(day)
        File(source, counts[day]["database_sha256"]).verify()
        target = FOLDER / f"NIFTY-{day}.sqlite"
        if not target.exists():
            shutil.copyfile(source, target)
            rebuilt = minute_from_seconds(native_path(day, register), day)
            with closing(sqlite3.connect(target)) as conn, conn:
                if conn.execute("select count(*) from candles where kind='option' and substr(datetime,12,8)<?",
                                (NOON,)).fetchone()[0]:
                    raise ValueError(f"Snapshot already holds earlier option bars: {day}")
                conn.executemany(
                    "insert into candles (kind, underlying, expiry, strike, opt, interval, datetime, open, high,"
                    " low, close, volume) values ('option','NIFTY',?,?,?,'1minute',?,?,?,?,?,?)",
                    [(day, strike, side, f"{day} {minute}:00", *values)
                     for (strike, side, minute), values in sorted(rebuilt.items()) if minute < "12:00"])
        made[day] = C.digest(target)
    return made


def binding():
    original = C.read(E.FREEZE)
    files = [C.HERE / n for n in ("coverage598.py", "morning-coverage-parity.json", "entries-freeze.json",
                                  "entries594.py", "recompute594.py", "EN598-599-results.json")]
    files += [C.EN584 / "benchmark.py"] + [p for p in sorted(B.ENGINE.glob("*.py")) if not p.name.startswith("test_")]
    sessions = build()
    profile = original["profiles"]["EN598_MORNING"]
    return dict(
        family="EN598 coverage completion",
        added_after="the original EN598 result was seen; it stays on record beside this one",
        files={p.resolve().relative_to(C.ROOT).as_posix(): C.digest(p) for p in files},
        python=platform.python_version(), numpy=np.__version__,
        window=profile["window"], events={d: profile["events"].get(d, []) for d in sessions},
        sessions=sessions, scenarios=original["scenarios"], primary=original["primary"],
        decisions=original["decisions"],
        completed_book="2024-2025 books of the original freeze plus these 2026 books",
        unchanged="signals, picker, fills, fees, exits, wallet and decision rules")


def replay(day, sha, events, window):
    spec = E.sidecar("NIFTY", day, sha, window)
    spec = replace(spec, database=File(FOLDER / f"NIFTY-{day}.sqlite", sha))
    tape = BarTape(spec)
    books = {}
    for delay, ticks, fee_add, nblp in B.SCENARIOS:
        tape.spec = replace(spec, tariff=replace(spec.tariff, fixed=spec.tariff.fixed + fee_add))
        settings, rules = Settings(delay, ttl=60), BarRules(60, ticks, no_better_than_last=nblp)
        enter = E.make_policy(tape, "EN598_MORNING", [(m * 60, d) for m, d in events], window)
        result = simulate(tape, settings, rules, enter, period=60)
        audit_bars(tape, settings, rules, result)
        for order in result["orders"]:
            meta = tape.options[order["token"]]
            order["contract"] = f"NIFTY-{day}-{meta['strike']:g}-{meta['type']}"
        books[E.scenario_key(delay, ticks, fee_add, nblp)] = result
    return books


def strip(orders):
    """Order identity without the engine's per-tape series numbers and row positions."""
    return [{k: v for k, v in o.items() if k not in ("token", "packet")} for o in orders]


def run():
    committed(FREEZE)
    sealed = C.read(FREEZE)
    if sealed != binding():
        raise ValueError("Coverage freeze differs from the current files")
    original = C.read(E.FREEZE)
    window = tuple(sealed["window"])
    completed, checked = {}, Counter()
    books_folder = C.LOCAL / "entry-books-completed"
    books_folder.mkdir(parents=True, exist_ok=True)
    for day in original["sessions"]:
        old = C.read(E.BOOKS / f"EN598_MORNING-NIFTY-{day}.json")["books"]
        if day not in sealed["sessions"]:
            completed[day] = old
            continue
        events = [tuple(c) for c in sealed["events"][day]]
        # Check: from 12:01 the completed snapshot must reproduce the original books exactly.
        later = replay(day, sealed["sessions"][day], [c for c in events if c[0] >= 721], window)
        for key in old:
            if strip(later[key]["orders"]) != strip(old[key]["orders"]) or later[key]["cash"] != old[key]["cash"]:
                raise ValueError(f"Completed snapshot changes the after-noon book: {day} {key}")
            checked["after_noon_books_identical"] += 1
        completed[day] = replay(day, sealed["sessions"][day], events, window)
        C.write_new(books_folder / f"NIFTY-{day}.json", dict(freeze_sha256=C.digest(FREEZE), books=completed[day]))
    keys = [E.scenario_key(*s) for s in sealed["scenarios"]]
    scenarios = {k: E.summary({d: b[k] for d, b in completed.items()}) for k in keys}
    primary = {label: scenarios[key] for label, key in sealed["primary"].items()}
    counts = C.read(E.COUNTS)["indices"]["NIFTY"]["sessions"]
    ledger = {label: {d: E.campaigns(completed[d][sealed["primary"][label]]) for d in completed
                      if completed[d][sealed["primary"][label]]["orders"]} for label in ("A", "B")}
    splits = {}
    for label in ("A", "B"):
        rows = [(d, c) for d, items in ledger[label].items() for c in items]
        splits[label] = {}
        for tag, keep in (
                ("2024_2025_before_1200", lambda d, c: d < "2026" and c["decision_minute"] < 720),
                ("2024_2025_1200_1300", lambda d, c: d < "2026" and c["decision_minute"] >= 720),
                ("2026_before_1200", lambda d, c: d >= "2026" and c["decision_minute"] < 720),
                ("2026_1200_1300", lambda d, c: d >= "2026" and c["decision_minute"] >= 720),
                ("all_before_1200", lambda d, c: c["decision_minute"] < 720),
                ("all_1200_1300", lambda d, c: c["decision_minute"] >= 720)):
            chosen = [c for d, c in rows if keep(d, c)]
            splits[label][tag] = dict(trades=len(chosen), wins=sum((c["net"] or 0) > 0 for c in chosen),
                                      net=sum(c["net"] or 0 for c in chosen))
    parents = {d: bool(counts[d]["raw"]["ORIGINAL"]) for d in completed}
    by_parent = {label: {tag: sum(completed[d][sealed["primary"][label]]["realized_net"] for d in completed
                                  if parents[d] == flag)
                         for tag, flag in (("dates_with_an_original_cue", True), ("dates_without_one", False))}
                 for label in ("A", "B")}
    # Second reconstruction of the new books from the completed snapshots, with no engine code.
    coverage = C.read(B.COVERAGE)["days"]["NIFTY"]
    compared, mismatches, _ = R.check(
        lambda d, k: completed[d][k], {d: sealed["events"][d] for d in sealed["sessions"]}, window,
        sealed["sessions"], coverage, sealed["scenarios"], lambda d: FOLDER / f"NIFTY-{d}.sqlite")
    if mismatches:
        raise ValueError(f"Second reconstruction differs: {mismatches[:5]}")
    return dict(
        stage="EN598 morning with 2026 mornings supported; added after the original result", unit="paise",
        freeze_sha256=C.digest(FREEZE), completed_dates=len(sealed["sessions"]), checks=dict(checked),
        second_reconstruction=dict(books=compared["books"], orders=compared["orders"], mismatches=len(mismatches)),
        scenarios=scenarios, campaigns=ledger, splits=splits, by_parent_activity=by_parent,
        development_lead=primary["A"]["net"] > 0 and primary["B"]["net"] > 0,
        passes_en602_gate=(all(primary[k]["net"] > 0 for k in ("A", "B", "A_plus5", "B_plus5"))
                           and all(primary[k]["net_without_two_best_dates"] > 0 for k in ("A", "B"))))


if __name__ == "__main__":
    task = sys.argv[1]
    if task == "parity":
        C.write_new(C.Path(sys.argv[2]), parity())
    elif task == "build":
        print(len(build()), "completed snapshots")
    elif task == "freeze":
        C.write_new(FREEZE, binding())
    elif task == "run":
        C.write_new(C.Path(sys.argv[2]), run())
    else:
        raise ValueError(task)
