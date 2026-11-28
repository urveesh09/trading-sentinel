"""Real exposed Nov17 prefix receipts; compare clocks without pricing any policy."""
from bisect import bisect_right
from collections import Counter
from copy import copy
from functools import lru_cache

from docs.research.simulation.expiry_replay.bars import BarSession, BarTape
from docs.research.simulation.expiry_replay.parity import context
from docs.research.simulation.expiry_replay.workflow import read, write_new

from roster import HERE, LOCAL
from witness import independent_window, physical_prefix

CLOCKS = (13*3600+20*60+1, 14*3600+10*60+1, 15*3600-1)


def received_prefix(tape, clock):
    view = copy(tape)
    view.raw = {}
    for token, rows in tape.raw.items():
        n = rows["recv"].searchsorted(clock, side="left")
        view.raw[token] = {key: values[:n] if key != "registered" else values
                           for key, values in rows.items()}
    return view


def bar_prefix(tape, clock):
    view = copy(tape)
    view.raw = {}
    view.starts = {}
    view.options = {}
    for token, starts in tape.starts.items():
        n = bisect_right(starts, clock-2)
        view.raw[token] = tape.raw[token][:n]
        view.starts[token] = starts[:n]
        if token in tape.options and n:
            view.options[token] = tape.meta[token]
    view.aggregate = lru_cache(maxsize=256)(BarTape.aggregate.__get__(view))
    return view


def run():
    spec = BarSession.read(LOCAL/"sessions/NIFTY-2026-11-17.json")
    bars = BarTape(spec)
    _, study, raw, _ = context()
    fee = study.fees()["base"]
    q = study.sources("EN527", raw, fee, Counter())
    result = {}
    for clock in CLOCKS:
        result[str(clock)] = {}
        prefix_q = study.sources("EN527", received_prefix(raw, clock), fee, Counter())
        def q_rows(rows):
            return [(x.cue.clock, x.side, raw.options[x.cue.token]["strike"], x.cue.limit,
                     x.cue.anchor, x.boundary) for x in rows if x.cue.clock < clock]
        for name in ("break", "retest"):
            full, cut = q_rows(q[name]), q_rows(prefix_q[name])
            if full != cut:
                raise ValueError(f"Q lookahead in {name} at {clock}")
            result[str(clock)]["Q_"+name] = full
        for mode in ("STRICT", "OBSERVED_PARTIAL"):
            full = physical_prefix(bars, clock, mode=mode)
            cut = physical_prefix(bar_prefix(bars, clock), clock, mode=mode)
            if full != cut:
                raise ValueError(f"S lookahead in {mode} at {clock}")
            for row in full:
                if row[1] == "break":
                    _, _, side, boundary, k, setup, _ = row
                    hi, lo, threshold = independent_window(bars, setup, mode != "STRICT")
                    if boundary != (hi if side == 1 else lo) or abs(threshold-k) > 1e-9:
                        raise ValueError("Independent field reconstruction differs")
            result[str(clock)]["S_"+mode] = full
    return dict(scope="exposed clocks, strike, limit and boundary; no execution pricing",
                clocks=result)


if __name__ == "__main__":
    report = run()
    write_new(HERE/"prefix.json", report)
    print({t:{k:len(v) for k,v in x.items()} for t,x in report["clocks"].items()})
