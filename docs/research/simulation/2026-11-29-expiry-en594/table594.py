"""One per-clock table per admitted date, reused by EN594-EN601. Counts only; no order or price result.

    python -B table594.py <new-output.json>
"""
from contextlib import contextmanager
import json
import sys

import numpy as np

import common594 as C
import predicates594 as P
import minute_inputs as M  # EN584 guarded minute builders (never loads protected rows)


def _finite(row):
    return bool(np.isfinite(row).all())


@contextmanager
def own_signal_scope(tape):
    """The research builder caches directions under id(tape), a reusable memory address.

    EN584's state() ends in a step that evicts this tape's entries. Any research call
    made after it must evict too, or a later tape at the same address reads them.
    """
    L4 = M.data8.L7.L4
    caches = (L4.M.L.CACHE, L4.M.N._DIR)

    def evict():
        for cache in caches:
            for key in [k for k in cache if isinstance(k, tuple) and k and k[0] == id(tape)]:
                del cache[key]

    evict()
    try:
        yield
    finally:
        evict()
        assert not any(isinstance(k, tuple) and k and k[0] == id(tape) for cache in caches for k in cache)


def rows_for(tape, spec, certain, signal, fullday):
    L7 = M.data8.L7
    L4 = L7.L4
    with own_signal_scope(tape):
        research = {name: np.array(L4.M.directions(tape, rule))
                    for name, rule in (("vec_e032", L7.E032), ("vec_env", L7.E03_ENV))}
    # state() built the masked arrays. They must equal this tape's own vector after the coverage mask.
    for name, masked in (("vec_e032", tape.e032), ("vec_env", tape.e03)):
        expected = [int(d) if d and L4.available(tape, i, int(d)) else 0 for i, d in enumerate(research[name])]
        if expected != [int(v) for v in masked]:
            raise ValueError(f"Research source is not this tape's own: {tape.und} {tape.day} {name}")
    bars = C.bars_of(tape)
    minute = [int(v) for v in tape.minute]
    spot = [[float(v) for v in row] for row in tape.x]
    future = [[float(v) for v in row[:4]] for row in tape.f]
    series = next(iter(tape.S9.values()))
    threshold = float(tape.q9["REF"])
    out = []
    for i in range(tape.n):
        reason, reading = C.verdict(signal, bars, i)
        every, every_reading = C.verdict(fullday, bars, i)
        mine = P.evaluate(minute, spot, future, i)
        seen = np.isfinite(tape.q[i, :, 3]) & (tape.q[i, :, 4] > 0)
        row = dict(
            m=minute[i], index=_finite(tape.x[i]), future=_finite(tape.f[i, :4]), options=int(seen.sum()),
            valid=mine["valid"], invalid=mine["invalid"], d=mine["direction"],
            er=mine["er"], atr=mine["atr"], stretch=mine["stretch"],
            states=[mine["states"][name] for name in P.MARKET],
            pure=reason, pure_d=reading.direction if reading else 0,
            full=every, full_d=every_reading.direction if every_reading else 0,
            full_er=every_reading.efficiency if every_reading else None,
            full_atr=every_reading.atr if every_reading else None,
            vec_e032=int(research["vec_e032"][i]), vec_env=int(research["vec_env"][i]),
            e032=int(tape.e032[i]), e03=int(tape.e03[i]), late_base=int(tape.base14["N"][i]),
            S=float(series[i]) if np.isfinite(series[i]) else None)
        # Option-coverage gate of the research builder, evaluated at the pure direction.
        side = mine["direction"]
        row["covered"] = bool(side and L4.available(tape, i, side))
        for name, d in (("up", 1), ("down", -1)):
            progress = False
            if i >= 2:
                future3 = tape.f[i - 2:i + 1, 3]
                row[f"fut3_{name}"] = bool(np.isfinite(future3).all() and d * (future3[-1] - future3[0]) > 0)
                for j in np.flatnonzero(tape.kinds == d):
                    prices = tape.q[i - 2:i + 1, j, 3]
                    if np.isfinite(prices).all() and L4.bid_of(prices[-1]) > L4.bid_of(prices[0]):
                        progress = True
                        break
            else:
                row[f"fut3_{name}"] = False
            row[f"bid3_{name}"] = progress
        out.append(row)
    return dict(day=tape.day, index=tape.und, certain_p21=bool(certain), dated_lot=spec.lot,
                oi_threshold=threshold if np.isfinite(threshold) else None, rows=out)


def build():
    signal, identity = C.pure_signal()
    fullday, fullday_identity = C.cloned_signal(0, 1440)
    roster = C.source_counts()
    out = dict(scope="EN584 admitted exposed dates; counts and source inputs only",
               production_sha256=C.PROD_SHA, pure_identity=identity, fullday_identity=fullday_identity,
               dates={})
    for index in C.INDICES:
        wanted = set(roster[index]["dates"])
        for tape, spec, certain in M.panels(index):
            if tape.day not in wanted:
                raise ValueError(f"Unrostered date: {index} {tape.day}")
            out["dates"][f"{index}-{tape.day}"] = rows_for(tape, spec, certain, signal, fullday)
        built = {k for k in out["dates"] if k.startswith(index + "-")}
        if built != {f"{index}-{day}" for day in wanted}:
            raise ValueError(f"Table does not cover the roster: {index}")
        print(index, len(built), "dates tabled", flush=True)
    return out


if __name__ == "__main__":
    C.LOCAL.mkdir(exist_ok=True)
    with open(sys.argv[1], "x", encoding="utf-8") as handle:   # never replace a table
        json.dump(build(), handle, sort_keys=True, separators=(",", ":"), allow_nan=False)
