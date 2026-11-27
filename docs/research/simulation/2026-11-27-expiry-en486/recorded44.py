"""Re-evaluate frozen market sources on November's retained trade evidence."""
from collections import Counter
from copy import copy
from datetime import datetime
from pathlib import Path
import sqlite3
import sys

from common44 import ARMS, HERE, OLD, ROOT, SOURCES, freeze, guard, read, sha, write
from economic44 import BASE_SPEC, FLOORS, config_rows, isolated_tape, source_map
from economics43 import ENGINE, replay
from evidence43 import P, archived
from common43 import A

import numpy as np
import data24

DAYS = ("2026-11-16", "2026-11-17")
RECORDER = Path.home() / "sentinel-operations" / "tr01-export-20261118"
PACKETS = HERE.with_name("2026-11-18-expiry-en41") / "_local"
DIRECTION_WINDOW = (780, 900)
LAST_SALE = 914


def minute_label(minute):
    return f"{int(minute)//60:02}:{int(minute)%60:02}"


def metadata(day):
    return [__import__("json").loads(line) for line in (RECORDER / day / "instruments.jsonl").
            read_text(encoding="utf-8").splitlines() if line.strip()]


def database_coverage():
    result = {day: [] for day in DAYS}
    sql = """select underlying,kind,expiry,interval,count(*),min(datetime),max(datetime),
             count(distinct strike||':'||opt) from candles where datetime>=? and datetime<?
             group by underlying,kind,expiry,interval"""
    with sqlite3.connect(data24.DB.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for day in DAYS:
            result[day] = [list(row) for row in db.execute(sql, (day, day + " 23:59:59"))]
    return result


def observed_window(raw, length):
    return np.isfinite(raw[:, :4]).all(axis=1).reshape(-1, 60)[:length].sum(axis=1)


def good_minutes(t):
    return np.isfinite(t.x).all(axis=1) & np.isfinite(t.f).all(axis=1)


def source_receipt(t, config, settings, spec):
    plans = source_map(t, config, settings, spec)
    earliest = next((i for i, m in enumerate(t.minute) if 780 <= m < 900 and i >= 21
                     and good_minutes(t)[i-21:i+1].all()), None)
    return plans, dict(first_completed_market_warmup=None if earliest is None else minute_label(t.minute[earliest]),
                       plan_clocks=[dict(minute=minute_label(t.minute[i]), side=int(plan["d"]))
                                    for i, plan in sorted(plans.items())],
                       available_market_minutes=int(good_minutes(t).sum()),
                       initial_cap=settings["initial_cap"], one_slot_default=True,
                       cost_gate=settings.get("r29", {}).get("gate29"),
                       exit_overlay=settings.get("r30", {}).get("exit", "NATIVE_LEASE"),
                       paid_add_config=bool(settings.get("add") or settings.get("r25")))


def locked_inputs():
    received = read(OLD / "received43.json")
    data_archive = read(data24.META)
    expected_db = data_archive["member_hashes"][data24.DB.name]
    if sha(data24.DB) != expected_db:
        raise ValueError("November trade database differs from its archived checksum")
    output = {"trade_database_sha256": expected_db, "retained_recordings": {}}
    for entry in received["received"]:
        path = PACKETS / entry["path"]
        if sha(path) != entry["sha256"]:
            raise ValueError(f"Received packet snapshot differs: {path}")
        day = entry["date"]
        root = RECORDER / day
        output["retained_recordings"][day] = dict(packet=entry["sha256"],
            instruments=sha(root / "instruments.jsonl"),
            manifest=sha(root / "manifest.json"))
    return output


def prepare_rows():
    raw_days = database_coverage()
    sources = config_rows()
    out = {}
    for day in DAYS:
        instruments = metadata(day)
        expires = sorted({x["underlying"] for x in instruments if x["type"] in ("CE", "PE") and x["expiry"] == day})
        row = dict(registered_expiries=expires, metadata_rows=len(instruments), sqlite=raw_days[day],
                   side_books={})
        for index in ("NIFTY", "SENSEX"):
            if index not in expires:
                row["side_books"][index] = {
                    "status": "NO_SAME_DAY_SERIES_IN_RETAINED_DATED_METADATA",
                    "nearest_registered_expiry": min((i["expiry"] for i in instruments
                      if i["underlying"] == index and i["type"] in ("CE", "PE")), default=None)}
                continue
            if not raw_days[day]:
                row["side_books"][index] = {"status": "NO_OBSERVED_TRADE_BAR_SOURCE"}
                continue
            native = data24.load_native(index, day)
            t = native.minute_tape24
            spec = BASE_SPEC(t)
            dated = {(i["strike"], i["type"]): i for i in instruments
                     if i["underlying"] == index and i["expiry"] == day and i["type"] in ("CE", "PE")}
            for strike, side in zip(t.strikes, t.kinds, strict=True):
                key = float(strike), "CE" if side == 1 else "PE"
                assert dated[key]["lot_size"] == spec.lot and dated[key]["tick_size"] == .05
            i_win = (t.minute >= DIRECTION_WINDOW[0]) & (t.minute <= LAST_SALE)
            seconds = {k: observed_window(v, t.n) for k, v in
                       (("index", native.index_obs24), ("future", native.future_obs24))}
            q_counts = np.isfinite(native.option_obs24[:, :, :4]).all(axis=2).reshape(t.n, 60, -1).sum(axis=1)
            coverage = {k: dict(partial=int(np.count_nonzero((v[i_win] > 0) & (v[i_win] < 60))),
                                empty=int(np.count_nonzero(v[i_win] == 0)),
                                full=int(np.count_nonzero(v[i_win] == 60)))
                        for k, v in seconds.items()}
            coverage["option_complete_contract_minutes"] = int(np.count_nonzero(q_counts[i_win] == 60))
            coverage["option_observed_contract_minutes"] = int(np.count_nonzero(q_counts[i_win]))
            entry_minutes = [i for i, m in enumerate(t.minute) if 780 <= m < 900 and np.isfinite(t.close[i])]
            # Original choosers never look outside the declared prefilter.
            menu = []
            for i in entry_minutes:
                atm = round(t.close[i] / spec.step) * spec.step
                relevant = {(atm + offset * spec.step, right)
                            for offset in range(-spec.pre//spec.step, spec.pre//spec.step + 1)
                            for right in ("CE", "PE")}
                covered = {(float(k), "CE" if s == 1 else "PE") for j, (k, s) in
                           enumerate(zip(t.strikes, t.kinds, strict=True)) if q_counts[i, j] > 0}
                if relevant <= covered:
                    menu.append(i)
            eligible = dict(status="TRADE_BAR_SOURCE_DIAGNOSTIC", contracts_on_tape=len(t.strikes),
                            contracts_in_metadata=len(dated), coverage=coverage,
                            menu_clock_count=len(menu), entry_clock_count=len(entry_minutes),
                            full_universe_certified=False,
                            sources={s: source_receipt(isolated_tape(t), c, z, spec)[1]
                                     for s, (c, z) in sources.items()})
            row["side_books"][index] = eligible
        out[day] = row
    return out


def prepare():
    inputs = locked_inputs()
    rows = prepare_rows()
    write(HERE / "recorded-counts.json", rows)
    historical = {}
    for index in ("NIFTY", "SENSEX"):
        historical[index] = {s: archived(s, index)[1]["sha256"] for s in SOURCES}
    freeze("recorded-v2", [Path(__file__), Path(data24.__file__), data24.META, OLD / "received43.json",
                        OLD / "economics43.py", P.HERE / "sources34.py", P.HERE / "engine34.py",
                        HERE / "recorded-counts.json"],
           dict(inputs=inputs, historical_controls=historical, date_scope=DAYS,
                execution="M from observed second trades; deadline-safe FIFO bridge, no Q monetary claim",
                source="unchanged frozen B/L/P21 effective minute contracts"))


def truncate(t, last):
    stop = last + 2  # Last array row is reserved by the ancestor for arrival.
    from data import Tape
    view = Tape(t.day, t.x[:stop], t.f[:stop], t.q[:stop], t.strikes, t.kinds,
                t.symbols, t.now[:stop], t.minute[:stop], t.invalid)
    view.und = t.und
    view.oi8 = t.oi8[:stop]
    return data24.prepare_minute(view)


def plan_signature(plan):
    return ENGINE.encode(plan)


def score():
    seal = guard("recorded-v2")
    assert seal["inputs"] == locked_inputs()
    baseline = read(HERE / "recorded-counts.json")
    result = {"sessions": baseline, "historical_controls": seal["historical_controls"], "recomputed": {}}
    for day, receipt in baseline.items():
        for index, eligibility in receipt["side_books"].items():
            if eligibility["status"] != "TRADE_BAR_SOURCE_DIAGNOSTIC":
                continue
            t = data24.load_native(index, day).minute_tape24
            spec = BASE_SPEC(t)
            for source, (config, settings) in config_rows().items():
                tape = isolated_tape(t)
                plans, note = source_receipt(tape, config, settings, spec)
                assert note == eligibility["sources"][source]
                entry, middle, last = (int(np.searchsorted(t.minute, m)) for m in (780, 845, 899))
                checkpoints = sorted({entry, middle, last, *plans})
                for end in checkpoints:
                    truncated = source_map(truncate(t, end), config, settings, spec)
                    assert {i: plan_signature(p) for i, p in truncated.items() if i <= end} == {
                        i: plan_signature(p) for i, p in plans.items() if i <= end}, (source, day, end)
                values = {}
                for arm in ARMS:
                    raw = replay(tape, config, settings, plans, spec, arm, A.OPENING, A.OPENING-FLOORS["PRIMARY"])
                    # This remains a diagnostic when minute chain or execution coverage is partial.
                    values[arm] = raw
                result["recomputed"][f"{day}|{index}|{source}"] = dict(
                    diagnostics=note, prefix_checks=len(checkpoints), lane="M_PROXY_OBSERVED_SECOND_BARS",
                    complete_execution_claim=False, options_available_only_in_joined_menu=True,
                    arms=values)
    write(HERE / "recorded44.json", result)
    print({key: [(arm, v["campaigns"], v["unresolved"]) for arm, v in row["arms"].items()]
           for key, row in result["recomputed"].items()}, flush=True)


if __name__ == "__main__":
    {"freeze": prepare, "score": score}[sys.argv[1]]()
