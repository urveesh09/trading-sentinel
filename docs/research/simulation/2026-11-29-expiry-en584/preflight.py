"""EN584–586 source identity and activity census, without pricing new orders."""
from collections import Counter
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

import minute_inputs as M
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new

HERE = M.HERE
OLD46 = M.OLD
PLAN46 = M.SIM / "2026-11-27-expiry-en516-plan"
sys.path.insert(0, str(PLAN46))
from review46 import isolated_signal, PROD
from anatomy46 import e032


def observed(tape, i):
    lo = i - 11
    return (lo >= 0 and np.all(np.diff(tape.minute[lo:i + 1]) == 1)
            and np.isfinite(tape.x[lo:i + 1, :4]).all()
            and np.isfinite(tape.f[lo:i + 1, :4]).all())


def occurrence(tape, spec, i, plan):
    engine = M.E.ENGINE.L4
    with patch.object(engine, "spec_of", lambda _: spec):
        legacy = M.B.expression(tape, i, plan, spec, 250_000, 3_000_000)
        full = M.B.expression(tape, i, plan, spec, 1_000_000, 3_000_000)
    return dict(clock=int(tape.minute[i]), side=plan["d"], branch=M.branch(tape, plan),
                legacy_contract=tape.symbols[legacy["j"]] if legacy else None,
                full_contract=tape.symbols[full["j"]] if full else None,
                legacy_limit=legacy["limit"] if legacy else None, full_limit=full["limit"] if full else None)


def census():
    prod_signal = isolated_signal()
    # This is an archived count receipt. Only admitted dates participate below.
    baseline = read(OLD46 / "anatomy46.json")
    out = {}
    for index in M.E.INDICES:
        result = {}
        branch_counts = Counter()
        possible = Counter()
        for tape, spec, exact in M.panels(index):
            raw = M.raw_plans(tape, spec)
            native = e032(tape, prod_signal)
            old = baseline[index]
            if native["passed"] != old["e032"][tape.day]["passed"]:
                raise ValueError(f"Raw E03.2 source parity: {index} {tape.day}")
            legacy_clocks = old["p21"]["ordinary"][tape.day]["market_thesis_clocks"]
            same_clock = legacy_clocks if exact else [i for i in legacy_clocks if i >= 870]
            if sorted(int(tape.minute[i]) for i in raw) != same_clock:
                raise ValueError(f"Raw P21 clock parity: {index} {tape.day}")
            events = [occurrence(tape, spec, i, plan) for i, plan in raw.items()]
            for row in events:
                branch_counts[row["branch"]] += 1
                possible[row["branch"]] += bool(row["full_contract"])
            coverage = {}
            for first, last, name in ((570, 720, "morning"), (720, 780, "midday"),
                                      (780, 870, "early"), (870, 900, "late")):
                ixs = [i for i, clock in enumerate(tape.minute) if first <= clock < last]
                coverage[name] = dict(expected=len(ixs), warm=sum(bool(observed(tape, i)) for i in ixs),
                    option_minutes=sum(bool(np.isfinite(tape.q[i, :, 3]).any()) for i in ixs))
            result[tape.day] = dict(dated_lot=spec.lot, exact_p21=bool(exact),
                e032=native["passed"], p21=events, coverage=coverage,
                arch_early_theses=sum(i < 870 for i in legacy_clocks) if index == "NIFTY" else None)
        out[index] = dict(dates=result, branches=dict(branch_counts), original_full_expressions=dict(possible))
        print(index, len(result), "fully reconstructible histories", sum(d["exact_p21"] for d in result.values()),
              "theses", dict(branch_counts), "room expressions", dict(possible), flush=True)
    return dict(scope="Affirmatively exposed common minute dates; seal trumps old exposure labels",
                production_signal_sha256=digest(PROD / "python-engine/expiry_e02.py"),
                original_inputs={str(path): M.checked(path, expected) for path, expected in M.inputs().items()},
                original_oi_inputs={str(path): M.checked(path)
                                    for path in sorted({M.prep7.SEALED[y] for y in ("2024", "2025", "2026")})},
                indices=out)


if __name__ == "__main__":
    write_new(Path(sys.argv[1]), census())
