"""A conditional source comparison using archived thesis clocks and the shared book."""
from collections import Counter
from dataclasses import asdict, replace
from itertools import product
from math import floor
from pathlib import Path
import platform
import sys

import numpy as np

import archives as A
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules, bar_cues, simulate
from docs.research.simulation.expiry_replay.bar_snapshot import snapshot
from docs.research.simulation.expiry_replay.bars import BarSession, BarTape
from docs.research.simulation.expiry_replay.engine import Intent, Settings, reserve
from docs.research.simulation.expiry_replay.evidence import Calendar, File, Tariff
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

HERE = A.HERE
LOCAL = HERE / "_local"
SOURCE = Path(read(A.SIM / "2026-11-28-expiry-en564/roster.json")["source"])
COVERAGE = A.SIM / "2026-11-27-expiry-en476/economics-coverage43.json"
PLAN = HERE.with_name(HERE.name + "-plan") / "PROPOSAL.md"
ENGINE = A.SIM / "expiry_replay"
CALENDAR = Calendar(556, 914, 780 * 60, 900 * 60, 912 * 60, 914 * 60)
SCENARIOS = [(delay, ticks, fee_add, nblp) for delay, ticks, fee_add, nblp
             in product((.25, 3), (1, 3), (0, 500), (False, True))]
SOURCES = ("E03.2_RAW", "P21_ARCHIVED_THESIS")


def group(events):
    """Count nonoverlapping same-side consecutive minute cues once."""
    groups = 0
    previous = None
    for clock, side in events:
        groups += previous != (clock - 60, side)
        previous = clock, side
    return groups


def choose(view, source, direction, maximum, tariff, reach):
    spot = view.latest(view.spot)
    if spot is None or spot.end != view.clock:
        return None
    side = "CE" if direction == 1 else "PE"
    choices = []
    for token, meta in view.options.items():
        distance = direction * (meta["strike"] - spot.close)
        if meta["type"] != side or not 0 < distance <= reach:
            continue
        bar = view.latest(token)
        if bar is None or bar.end != view.clock or bar.volume is None or bar.volume <= 0:
            continue
        tick = view.tick
        limit = floor(bar.close * 108 / tick + 1e-8) * tick
        if limit > 0 and reserve(1, limit, tariff) <= maximum:
            choices.append((distance, token, limit))
    if choices:
        _, token, limit = min(choices)
        return Intent(token, limit, source, direction=direction, entry_deadline=CALENDAR.entry_end)
    return None


def policy(tape, source, events):
    by_clock = dict(events)
    if len(by_clock) != len(events):
        raise ValueError("Duplicate source clock")
    tariff = tape.spec.tariff
    reach = 200 if tape.spec.underlying == "NIFTY" else 400
    def enter(view):
        direction = by_clock.get(view.clock)
        return choose(view, source, direction, 1_000_000, tariff, reach) if direction else None
    return enter


def events(index, day, row, archived):
    old = {}
    for item in archived["market"].values():
        clock, side = item["minute"], item["side"]
        if (item["index"], item["day"], item["source"], side) not in (
                (index, day, "P21", -1), (index, day, "P21", 1)):
            raise ValueError("Misbound archived thesis identity")
        if item["observed_at"][:16] != f"{day}T{clock // 60:02}:{clock % 60:02}":
            raise ValueError("Misbound archived thesis clock")
        old[clock] = side
    recovered = {p["clock"]: p["side"] for p in row["p21"]}
    expected = old if row["exact_p21"] else {k: v for k, v in old.items() if k >= 870}
    if recovered != expected:
        raise ValueError(f"Archived thesis side or clock discrepancy: {index} {day}")
    return {"E03.2_RAW": [(60 * c, s) for c, s in row["e032"]],
            "P21_ARCHIVED_THESIS": sorted((60 * c, s) for c, s in old.items())}


def dated_spec(index, day, row, path, sha):
    lot = row["lot"]
    buy_rate, sell_rate = row["tariff_component_proxy"]
    return BarSession(day, index, lot, row["tick_reference_paise"], "EN476 dated lots",
                      60, 0, None, CALENDAR, Tariff(2360, buy_rate, sell_rate, lot,
                      "EN476_RATE_PROXY_ROUNDED_SEPARATELY"), File(path, sha))


def count():
    source_counts = read(HERE / "source-counts.json")["indices"]
    coverage = read(COVERAGE)["days"]
    base = LOCAL / "benchmark-minute"
    base.mkdir(exist_ok=True)
    report = {}
    for index, panel in source_counts.items():
        prior = A.archived_theses(index, panel["dates"])
        sessions = {}
        for day, row in panel["dates"].items():
            clocks = events(index, day, row, prior[day])
            path = base / f"{index}-{day}.sqlite"
            sidecar = path.with_suffix(".json")
            try:
                if not sidecar.exists():
                    receipt = snapshot(SOURCE, path, [(index, day)], 60, spot_and_options=True)
                    write_new(sidecar, {"database_sha256": receipt})
                sha = read(sidecar)["database_sha256"]
                spec = dated_spec(index, day, coverage[index][day], path, sha)
                tape = BarTape(spec)
            except ValueError as error:
                if not str(error).startswith(("No same-expiry option bars", "Need one index")):
                    raise
                sessions[day] = dict(disposition="MISSING_EXPRESSION_TAPE", reason=str(error), clocks=clocks)
                continue
            passes = {}
            for fee_add in (0, 500):
                tape.spec = replace(spec, tariff=replace(spec.tariff, fixed=spec.tariff.fixed + fee_add))
                passes[str(fee_add)] = {
                    name: [(clk, p.direction) for clk, p in bar_cues(tape, policy(tape, name, source),
                           BarRules(60, 1), period=60)] for name, source in clocks.items()
                }
            sessions[day] = dict(disposition="COVERED", database_sha256=sha, clocks=clocks, actionable=passes)
        support = {}
        for fee in ("0", "500"):
            support[fee] = {}
            for arm in SOURCES:
                days = [row["actionable"][fee][arm] for row in sessions.values() if "actionable" in row]
                support[fee][arm] = dict(dates=sum(bool(x) for x in days), episodes=sum(group(x) for x in days))
        ready = all(s["dates"] >= 3 and s["episodes"] >= 10 for masks in support.values() for s in masks.values())
        report[index] = dict(sessions=sessions, support=support, ready=ready)
        print(index, "normalized actionable support", support, "ready", ready, flush=True)
    return report


def binding():
    inputs = [HERE / name for name in ("PLAN.md", "archives.py", "benchmark.py", "preflight.py",
                                      "minute_inputs.py", "source-counts.json", "benchmark-counts.json")]
    inputs += [PLAN, COVERAGE, A.PRE46 / "anatomy46.json"]
    inputs += [A.PRE44 / f"intent-{i}-P21.json" for i in ("NIFTY", "SENSEX")]
    inputs += [p for p in ENGINE.glob("*.py") if not p.name.startswith("test_")]
    inputs += [ENGINE / "protected-sessions.json"]
    return dict(files={str(p.relative_to(A.SIM).as_posix()): digest(p) for p in inputs},
                scenarios=SCENARIOS, python=platform.python_version(), numpy=np.__version__,
                calendar=asdict(CALENDAR), kind="Conditional archived thesis source benchmark",
                exit="Common 35% fee-net stop, 50% fee-net target, 480s and 15:12 request by 15:14",
                qty="One dated lot, no adds; independent 30k daily opening / 10k all-in")


def run():
    freeze = HERE / "benchmark-freeze.json"
    committed(freeze)
    sealed = read(freeze)
    if sealed != (binding() | {"scenarios": [list(x) for x in SCENARIOS]}):
        raise ValueError("Benchmark freeze differs")
    counts = read(HERE / "benchmark-counts.json")
    coverage = read(COVERAGE)["days"]
    folder = LOCAL / "benchmark-books"
    folder.mkdir(exist_ok=True)
    for index, panel in counts.items():
        if not panel["ready"]:
            continue
        for day, row in panel["sessions"].items():
            if row["disposition"] != "COVERED":
                continue
            out = folder / f"{index}-{day}.json"
            signature = digest(freeze)
            if out.exists():
                if read(out)["freeze_sha256"] != signature:
                    raise ValueError("Different resume freeze")
                continue
            path = LOCAL / "benchmark-minute" / f"{index}-{day}.sqlite"
            spec = dated_spec(index, day, coverage[index][day], path, row["database_sha256"])
            tape = BarTape(spec)
            books = {}
            for delay, ticks, fee_add, nblp in SCENARIOS:
                tape.spec = replace(spec, tariff=replace(spec.tariff, fixed=spec.tariff.fixed + fee_add))
                settings = Settings(delay, ttl=60)
                rules = BarRules(60, ticks, no_better_than_last=nblp)
                for name, cues in row["clocks"].items():
                    enter = policy(tape, name, cues)
                    result = simulate(tape, settings, rules, enter, period=60)
                    audit_bars(tape, settings, rules, result)
                    books[f"{name}|{delay}|{ticks}|{fee_add}|{int(nblp)}"] = result
            write_new(out, dict(freeze_sha256=signature, books=books))
        print(index, "normalized books audited", flush=True)


if __name__ == "__main__":
    task = sys.argv[1]
    if task == "count":
        write_new(HERE / "benchmark-counts.json", count())
    elif task == "freeze":
        write_new(HERE / "benchmark-freeze.json", binding())
    elif task == "run":
        run()
    else:
        raise ValueError(task)
