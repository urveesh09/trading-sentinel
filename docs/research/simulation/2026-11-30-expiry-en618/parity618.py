"""Before any new score: the cue builders and the money wiring against existing code and results.

    python -B parity618.py <new-receipt.json>

* CROSS13 equals the plan's cross-cues.json on both indices.
* The lattice limited to CROSS13's six contracts equals cross608.events, field for field.
* The lattice without the availability test equals the planner's lattice_count.scan with premium.
* The new money wiring reproduces the already-scored SENSEX CROSS prompt-fill books exactly.
Each comparison has a control that must differ. No new outcome is read.
"""
import json
import sys

import cues618 as C
import lab_run
import money618 as M
import parity617
import study618 as Study
from common618 import HERE, INDICES, SIM, STEP
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new

SAVED = SIM / "2026-11-29-expiry-sensex-open"
PLAN_CUES = parity617.CUES
PLANNER_COUNTS = dict(NIFTY=(191, 68), SENSEX=(238, 60))


def strict(events):
    return [(e["clock"], e["side"], float(e["strike"])) for e in events]


def cue_parity(settings):
    L4 = C.L4
    scan = parity617.planners_scan(L4)
    plan = json.loads(PLAN_CUES.read_text(encoding="utf-8"))
    out = {}
    for index in INDICES:
        total = dict(sessions=0, cross13=0, restricted_equal=0, no_availability=0, no_availability_dates=0,
                     lattice=0, availability_removed=0, availability_added=0, control_dates_differing=0)
        for day, tape in C.panels(index):
            spec = L4.spec_of(tape)
            base = C.cross13(tape, settings)
            wanted = [(c["clock"], c["side"], float(c["strike"])) for c in plan
                      if (c["index"], c["day"]) == (index, day)]
            if strict(base) != wanted:
                raise AssertionError(f"CROSS13 differs from the plan's list {index} {day}")
            only = C.cross13_contracts(tape, STEP[index])
            if C.lattice(tape, settings, only=only) != base:
                raise AssertionError(f"The limited lattice is not CROSS13 {index} {day}")
            looser = dict(settings, premium_confirmation=1)
            total["control_dates_differing"] += C.lattice(tape, looser, only=only) != base
            open_chain = C.lattice(tape, settings, available=None)
            theirs = [(m * 60, d, float(level)) for m, d, level in scan(tape, spec, 780, 900, 0, 1, 1)]
            if strict(open_chain) != theirs:
                raise AssertionError(f"The lattice differs from the planner's scan {index} {day}")
            real = C.lattice(tape, settings)
            total["sessions"] += 1
            total["cross13"] += len(base)
            total["restricted_equal"] += 1
            total["no_availability"] += len(open_chain)
            total["no_availability_dates"] += bool(open_chain)
            total["lattice"] += len(real)
            total["availability_removed"] += len(set(strict(open_chain)) - set(strict(real)))
            total["availability_added"] += len(set(strict(real)) - set(strict(open_chain)))
        if (total["no_availability"], total["no_availability_dates"]) != PLANNER_COUNTS[index]:
            raise AssertionError(f"The planner's counts are not reproduced {index} {total}")
        if not total["control_dates_differing"]:
            raise AssertionError("The one-rise control never differed")
        out[index] = total
        print(index, total, flush=True)
    return out


def money_parity(cues):
    """SENSEX CROSS13 through this study's wiring must equal the saved prompt-fill books."""
    results = read(SAVED / "results.json")
    source = M.Source(Study.lists_of(cues))
    books = orders = differing_control = 0
    labels = {}
    for day in sorted(cues["SENSEX"]):
        path = SAVED / "_local" / "books" / f"SENSEX-{day}.json"
        if digest(path) != results["book_hashes"][path.name]:
            raise AssertionError("A saved book differs from its receipt " + path.name)
        saved = read(path)["books"]
        tape = source.tape("CROSS13", "SENSEX", day)
        events = cues["SENSEX"][day]["CROSS13"]
        for side in M.SIDES:
            for ticks in (1, 10, 20, 40):
                mine = Study.plain(M.whole_book(tape, events, side, ticks))
                if mine != saved[f"CROSS|{side}|PROMPT|{ticks}"]:
                    raise AssertionError(f"Book differs {day} {side} {ticks}")
                for label in M.dispositions(tape, events, side, mine).values():
                    labels[label] = labels.get(label, 0) + 1
                differing_control += bool(mine["orders"]) and mine != saved[
                    f"CROSS|{side}|PROMPT|{10 if ticks == 1 else 1}"]
                books += 1
                orders += len(mine["orders"])
    if not orders or not differing_control:
        raise AssertionError("Nothing was compared, or the other-tick control never differed")
    return dict(books=books, orders=orders, books_differing_from_another_tick_level=differing_control,
                cue_labels_over_all_books=dict(sorted(labels.items())), mismatches=0)


def main(target):
    settings = lab_run.cross_settings()
    cue = cue_parity(settings)
    cues = Study.build_cues()
    Study.frozen_cues(cues)
    money = money_parity(cues)
    print("money", money, flush=True)
    write_new(HERE / target, dict(check="Cue and money-wiring parity before any new score", cues=cue,
                                  money_on_saved_sensex_cross_books=money, plan_cues_sha256=digest(PLAN_CUES),
                                  new_outcomes_read=False))


if __name__ == "__main__":
    main(sys.argv[1])
