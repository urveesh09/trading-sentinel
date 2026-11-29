"""C11: the lab's cue code against the existing code on exposed dates. No outcome is read.

    python -B parity617.py <new-receipt.json>

References, all run unmodified:
* cross608.events with the premium test and its option-data checks neutralised
  (a stand-in chain listing every strike with equal option values, zero premium
  rises) -> L1;
* the plan's evidence lattice_count.scan without premium -> L2 and L3b;
* real cross608.events -> the plan's cross-cues.json (CROSS13).
Also counted: cross608 with zero premium rises on the real option chain, which
still needs the level listed and nearby option bars (its `_avail` check). The lab
has no options for 2019-22, so it cannot apply either.
"""
import ast
import copy
import json
import math
import sys

import numpy as np

import cross608
import lab_rules as Rules
import lab_run as Run
import study604 as S
from common615 import HERE, PLAN_DIR
from docs.research.simulation.expiry_replay.workflow import digest, write_new

EVIDENCE = PLAN_DIR / "evidence" / "lattice_count.py"
CUES = PLAN_DIR / "evidence" / "cross-cues.json"


def planners_scan(L4):
    tree = ast.parse(EVIDENCE.read_text(encoding="utf-8"))
    body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "scan"]
    space = dict(math=math, np=np, L4=L4)
    exec(compile(ast.Module(body=body, type_ignores=[]), str(EVIDENCE), "exec"), space)
    return space["scan"]


def every_strike(tape, step):
    """The same tape with a stand-in chain: every strike listed, every option value 1."""
    low = math.floor(np.nanmin(tape.close) / step) * step - 1000
    high = math.ceil(np.nanmax(tape.close) / step) * step + 1000
    chain = [(float(k), d) for d in (1, -1) for k in range(int(low), int(high) + step, step)]
    out = copy.copy(tape)
    out.strikes = np.array([k for k, _ in chain])
    out.kinds = np.array([d for _, d in chain])
    out.symbols = [f"stand-in-{k:g}-{d}" for k, d in chain]
    out.q = np.ones((tape.n, len(chain), tape.q.shape[2]))
    return out


def keys(events):
    return [(e["clock"], e["side"], float(e["strike"] if "strike" in e else e["level"])) for e in events]


def main(target):
    L4 = S.M.data8.L7.L4
    scan = planners_scan(L4)
    plan_cues = json.loads(CUES.read_text(encoding="utf-8"))
    settings, out = Run.cross_settings(), {}
    for index, step in (("NIFTY", 50), ("SENSEX", 100)):
        total = dict(sessions=0, noise_equal=0, L1=0, L1_dates=0, L2=0, L2_dates=0, L3a=0, L3a_dates=0,
                     L3b=0, L3b_dates=0, cross13=0, cross13_dates=0, mismatched_dates=[],
                     dates_where_option_checks_change_L1=[], cues_removed_by_option_checks=0,
                     cues_added_by_option_checks=0)
        for tape, _, _ in Run.exposed_tapes(index):
            spec = L4.spec_of(tape)
            day = Run.tape_day(tape, step)
            total["sessions"] += 1
            total["noise_equal"] += bool(np.array_equal(Rules.noise_of(day.fut[:, 3]), tape.noise13, equal_nan=True))
            lab = {name: Rules.RULES[name](day) for name in ("L1", "L2", "L3a", "L3b")}
            for name, found in lab.items():
                total[name] += len(found)
                total[name + "_dates"] += bool(found)
            neutral = dict(settings, premium_confirmation=0)
            reference = cross608.events(every_strike(tape, step), neutral, spec, None)
            problems = []
            if keys(lab["L1"]) != keys(reference):
                problems.append("L1")
            for name, shift in (("L2", 0), ("L3b", .5)):
                theirs = [(m * 60, d, float(level)) for m, d, level in scan(tape, spec, 780, 900, shift, 0, 1)]
                if keys(lab[name]) != theirs:
                    problems.append(name)
            real = Run.real_cross(tape, settings)
            mine = [(c["clock"], c["side"], float(c["strike"])) for c in plan_cues
                    if (c["index"], c["day"]) == (index, day.day)]
            if keys(real) != mine:
                problems.append("CROSS13")
            total["cross13"] += len(real)
            total["cross13_dates"] += bool(real)
            with_options = cross608.events(tape, neutral, spec, None)
            if keys(with_options) != keys(reference):
                total["dates_where_option_checks_change_L1"].append(day.day)
                total["cues_removed_by_option_checks"] += len(set(keys(reference)) - set(keys(with_options)))
                total["cues_added_by_option_checks"] += len(set(keys(with_options)) - set(keys(reference)))
            if problems:
                total["mismatched_dates"].append([day.day, problems])
        out[index] = total
    value = dict(check="C11 event parity on exposed dates; no outcome read", indices=out,
                 plan_counts=dict(NIFTY=dict(L2=[256, 74], L3b=[266, 74], cross13=[133, 67]),
                                  SENSEX=dict(L2=[337, 60], L3b=[333, 62], cross13=[121, 57])),
                 evidence_sha256=digest(EVIDENCE), cross_cues_sha256=digest(CUES))
    for index, row in out.items():
        expected = value["plan_counts"][index]
        found = dict(L2=[row["L2"], row["L2_dates"]], L3b=[row["L3b"], row["L3b_dates"]],
                     cross13=[row["cross13"], row["cross13_dates"]])
        if found != expected or row["mismatched_dates"] or row["noise_equal"] != row["sessions"]:
            raise AssertionError(f"Parity failed {index}: {found} {row['mismatched_dates'][:5]} "
                                 f"noise {row['noise_equal']}/{row['sessions']}")
        print(index, {k: v for k, v in row.items() if not isinstance(v, list)},
              "option checks change", len(row["dates_where_option_checks_change_L1"]), "dates")
    write_new(HERE / target, value)


if __name__ == "__main__":
    main(sys.argv[1])
