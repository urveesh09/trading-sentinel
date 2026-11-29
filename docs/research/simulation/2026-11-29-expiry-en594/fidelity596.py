"""EN596 walks that need tapes: SENSEX CROSS's in-source cost ceiling, and the object-address cache hazard.

    python -B fidelity596.py cross <new-output.json>
    python -B fidelity596.py cache <new-output.json>
"""
import math
import sys

import numpy as np

import common594 as C
import minute_inputs as M
from table594 import own_signal_scope


def crossing_copy(tape, settings, ceiling):
    """policies14.crossing for its native control, with the one-lot cost ceiling made a parameter."""
    L4 = M.data8.L7.L4
    out = np.zeros(tape.n, np.int8)
    spec = L4.spec_of(tape)
    at = int(np.searchsorted(tape.minute, 780))
    lookup = {(float(k), int(d)): j for j, (k, d) in enumerate(zip(tape.strikes, tape.kinds))}
    if at >= tape.n or not np.isfinite(tape.close[at]):
        return out, []
    strike = round(tape.close[at] / spec.step) * spec.step
    contracts = [(lookup.get((float(strike + d * z * spec.step), d)), d) for d in (1, -1) for z in range(3)]
    seen, refused_by_ceiling = set(), []
    for i in range(max(at + 1, 31), tape.n):
        if tape.minute[i] >= 900:
            break
        choices = []
        for j, d in contracts:
            if j is None or j in seen:
                continue
            noise = tape.noise13[i]
            level = float(tape.strikes[j])
            basis = tape.f[i - 10:i, 3] - tape.close[i - 10:i]
            inputs = [noise, tape.close[i], tape.close[i - 1], tape.f[i, 3], tape.f[i - 1, 3], *basis]
            if not np.isfinite(inputs).all() or noise <= 0:
                continue
            band = settings["approach_noise"] * noise
            middle = float(np.median(basis))
            previous, current = d * (level - tape.close[i - 1]), d * (level - tape.close[i])
            if not (previous > band and current <= band and d * (level - (tape.f[i, 3] - middle)) <= band):
                continue
            n = settings["premium_confirmation"]
            prices = [L4.bid_of(float(v)) if np.isfinite(v) and v > 0 else math.nan for v in tape.q[i - n:i + 1, j, 3]]
            if not np.isfinite(prices).all() or not all(b > a for a, b in zip(prices, prices[1:])):
                continue
            ask = L4.ask_of(float(tape.q[i, j, 3])) if np.isfinite(tape.q[i, j, 3]) else math.inf
            if not L4._avail(tape, i, d):
                continue
            cost = L4.reserve(spec, ask, 1)
            if ceiling is not None and cost > ceiling:
                refused_by_ceiling.append((int(tape.minute[i]), d, round(float(cost), 2)))
                continue
            choices.append((abs(current), level, j, d))
        if choices:
            _, _, j, d = min(choices)
            seen.add(j)
            out[i] = d
    return out, refused_by_ceiling


def cross():
    import intent44 as I
    import policies15
    import policies14
    counts = C.read(C.EN584 / "benchmark-counts.json")["SENSEX"]["sessions"]
    config = I.parent.config("LEASE", type("T", (), {"und": "SENSEX"})())
    ceilings = {"source_1250": 1250, "no_source_ceiling": None, "owner_10000": 10_000}
    per_date, costs = {}, []
    identity = None
    for tape, spec, _ in M.panels("SENSEX"):
        base = policies15.base(config, tape)
        identity = dict(family=base.family, id=base.id, settings=dict(base.settings))
        original = policies14.crossing(tape, base)[0]
        row = {}
        for name, ceiling in ceilings.items():
            out, refused = crossing_copy(tape, base.settings, ceiling)
            row[name] = [[int(tape.minute[i]), int(out[i])] for i in np.flatnonzero(out)
                         if 780 <= tape.minute[i] < 900]
            if name == "source_1250":
                if not np.array_equal(out, original):
                    raise ValueError(f"Copy differs from the source CROSS rule: {tape.day}")
                costs += [item[2] for item in refused]
                row["refused_by_1250_evaluations"] = len(refused)
        archived = sorted([c // 60, s] for c, s in counts[tape.day]["clocks"]["P21_ARCHIVED_THESIS"])
        row["archived_p21_thesis"] = archived
        row["source_equals_archived_thesis"] = row["source_1250"] == archived
        per_date[tape.day] = row
    summary = {}
    for name in ceilings:
        dates = [d for d, r in per_date.items() if r[name]]
        summary[name] = dict(thesis_clocks=sum(len(r[name]) for r in per_date.values()), dates=len(dates),
                             dates_without_a_source_thesis=sum(bool(r[name]) and not r["source_1250"]
                                                              for r in per_date.values()))
    return dict(family="EN596", scope="SENSEX CROSS source, counts only; nothing is priced or traded",
                source=identity, dates=len(per_date), summary=summary,
                source_matches_archive_on_dates=sum(r["source_equals_archived_thesis"] for r in per_date.values()),
                mismatching_dates=[d for d, r in per_date.items() if not r["source_equals_archived_thesis"]],
                evaluations_refused_only_by_the_ceiling=len(costs),
                refused_one_lot_cost_rupees=dict(min=min(costs), median=float(np.median(costs)), max=max(costs))
                if costs else None, per_date=per_date)


def cache():
    """Two proofs. (1) The mechanism, deterministically. (2) The pre-fix table builder, replayed:
    the same walk with the eviction switched off, counting dates where the builder's guard fires.
    """
    from contextlib import nullcontext
    from unittest.mock import patch
    import table594
    L7 = M.data8.L7
    L4 = L7.L4
    lab = L4.M.L
    signal, _ = C.pure_signal()
    fullday, _ = C.cloned_signal(0, 1440)
    mechanism = None
    fired, tapes = [], 0
    with patch.object(table594, "own_signal_scope", lambda tape: nullcontext()):
        for tape, spec, certain in M.panels("NIFTY"):
            tapes += 1
            if mechanism is None:
                with own_signal_scope(tape):
                    own = np.array(L4.M.directions(tape, L7.E03_ENV))
                    # A stale entry under this address (here: an impossible marker array) is returned as-is.
                    rule = L7.E03_ENV
                    marker = np.full(tape.n, 7, np.int8)
                    key = (id(tape),) + tuple(getattr(rule, k) for k in
                                              ("setup", "look", "efficiency", "stretch", "start", "end", "confirmation"))
                    lab.CACHE[key] = marker
                    served = np.array(L4.M.directions(tape, rule))
                mechanism = dict(own_signal_values=sorted(set(own.tolist())),
                                 served_the_planted_entry=bool(np.array_equal(served, marker)))
            try:
                table594.rows_for(tape, spec, certain, signal, fullday)
            except ValueError as error:
                fired.append(str(error))
    return dict(family="EN596", scope="Deliberate reproduction in a scratch walk; no result uses these arrays",
                mechanism=mechanism, yielded_tapes=tapes, pre_fix_walk_dates_the_guard_rejected=len(fired),
                examples=fired[:6],
                observed_in_the_first_builder=["2025-03-20 read the entry written for 2025-02-06 (bar 808)",
                                               "2025-09-16 read the entry written for 2025-04-17 (bar 833)"],
                note="Which dates collide depends on memory allocation, so the count can differ between runs.")


if __name__ == "__main__":
    C.write_new(C.Path(sys.argv[2]), {"cross": cross, "cache": cache}[sys.argv[1]]())
    print("written", sys.argv[2])
