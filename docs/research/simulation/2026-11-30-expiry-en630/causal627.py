"""Causal check of the U-lead cues from raw rows. No result is read.

    python -B causal627.py <causal627.json>

Each date is rebuilt from the panel's raw source rows with the panel builder. At
every cue second T, removing or randomising every row of bars starting at T or
later must leave all cues up to T unchanged. Replacing the signal bar must change
cues somewhere. A planted rule that reads U at i+1 must be caught. The money
tape's contract picks pass EN615's cut and corrupt check.
"""
import random
import sys

import causal615
import causal618
import money618 as M
import study627 as Study
import ulead627 as U
from common630 import HERE
from docs.research.simulation.expiry_replay.workflow import write_new


def found(tape, upto, peek):
    return Study.plain([e for e in U.cues(tape, peek=peek) if upto is None or e["clock"] <= upto])


def check(days, rng, peek=0):
    out = dict(dates=0, rebuild_equals_panel=0, cue_seconds=0, violations=0, control_cues=0,
               control_changed=0)
    for day, row in sorted(days.items()):
        rows = causal618.raw_rows("SENSEX", day)
        full = found(causal618.rebuild("SENSEX", day, rows), None, peek)
        if peek == 0:
            if full != row["cues"]:
                raise AssertionError("The raw rebuild differs from the panel " + day)
            out["rebuild_equals_panel"] += 1
        out["dates"] += 1
        for second in sorted({e["clock"] for e in full}):
            at = causal618.stamp(day, second)
            before = [e for e in full if e["clock"] <= second]
            cut = [r for r in rows if r[5] < at]
            noisy = [r if r[5] < at else causal618.scrambled(rng, r) for r in rows]
            if len(cut) == len(rows):
                raise AssertionError(f"Nothing after the cue to remove {day} {second}")
            for other in (cut, noisy):
                out["violations"] += found(causal618.rebuild("SENSEX", day, other), second, peek) != before
            out["cue_seconds"] += 1
            signal = causal618.stamp(day, second - 60)
            moved = [causal618.scrambled(rng, r) if r[5] == signal else r for r in rows]
            here = [e for e in full if e["clock"] == second]
            out["control_cues"] += 1
            out["control_changed"] += [e for e in found(causal618.rebuild("SENSEX", day, moved), second, peek)
                                       if e["clock"] == second] != here
    return out


def main(target):
    rng = random.Random(627)
    days = Study.read(Study.COUNTS)["days"]
    real = check(days, rng)
    print("U-lead", real, flush=True)
    if real["violations"] or not real["control_changed"]:
        raise AssertionError("A later row changed a cue, or the control never fired")
    planted = check(days, random.Random(627), peek=1)
    print("planted look-ahead", planted, flush=True)
    if not planted["violations"]:
        raise AssertionError("The planted look-ahead rule was not caught")
    source = M.Source(Study.lists_of(days))
    picks = causal615.check_list(source, "ULEAD", "SENSEX", rng)
    print("money picks", picks, flush=True)
    if not picks["cues_checked"] or not picks["control_changed"]:
        raise AssertionError("The pick check compared nothing, or its control never failed")
    write_new(HERE / target, dict(check="Cut and corrupted rows from the cue second change no cue or pick",
                                  cue_builder_from_raw_rows=real, planted_u_at_next_bar=planted,
                                  planted_rule_caught=True, money_tape_picks=picks, results_read=False))


if __name__ == "__main__":
    main(sys.argv[1])
