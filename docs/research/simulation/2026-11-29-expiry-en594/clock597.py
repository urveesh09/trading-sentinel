"""EN597: feature clocks against polling. Cue counts only; nothing is priced.

The same twelve 60-second bars are built from native 1 s index AND futures rows at
phase offsets 0..50 s. Parity limits below were fixed and committed before the
first comparison was run.

    python -B clock597.py parity <new-output.json>
    python -B clock597.py run <parity.json> <new-output.json>
"""
from collections import Counter
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
import sys
from types import SimpleNamespace

import numpy as np

import common594 as C
from docs.research.simulation.expiry_replay.protection import allow_session

DATES = {"NIFTY": ("2026-08-25", "2026-09-01", "2026-09-08", "2026-09-15", "2026-09-22", "2026-09-29",
                   "2026-10-06", "2026-10-13", "2026-10-19", "2026-10-27"),
         "SENSEX": ("2026-08-20", "2026-08-27", "2026-09-03", "2026-09-10", "2026-09-17", "2026-09-24",
                    "2026-10-01", "2026-10-08")}
PHASES = (0, 10, 20, 30, 40, 50)
WINDOW = (780 * 60, 900 * 60)
FIRST_ROW, LAST_ROW = 12 * 3600 + 30 * 60, 15 * 3600 + 30 * 60
# Parity limits, over bars ending 13:00-15:00.
MIN_INDEX_COMPLETE_OHLC = .99     # minutes with all 60 native index rows: all four prices equal
MIN_FUTURE_CLOSE = .99            # minutes with any native futures row: close equal
MIN_COMPLETE_MINUTES = 60         # at least this many complete index minutes


def native_rows(source, index, day):
    allow_session(SimpleNamespace(underlying=index, date=day, exposure="EXPOSED"))
    if day not in C.source_counts()[index]["dates"]:
        raise PermissionError(f"Not an admitted exposed date: {index} {day}")
    out = {}
    with closing(sqlite3.connect(Path(source).resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        for kind in ("index", "future"):
            rows = conn.execute(
                "select datetime, open, high, low, close, expiry from candles where kind=? and underlying=?"
                " and interval='1second' and datetime>=? and datetime<? order by datetime",
                (kind, index, f"{day} 00:00:00", f"{day} 23:59:59")).fetchall()
            contracts = sorted({r[5] for r in rows})
            if len(contracts) != 1:
                raise ValueError(f"Expected one {kind} series on {index} {day}: {contracts}")
            data = {}
            for stamp, opened, high, low, close, _ in rows:
                h, m, s = (int(v) for v in stamp[11:19].split(":"))
                second = h * 3600 + m * 60 + s
                if second in data:
                    raise ValueError(f"Duplicate native second: {index} {day} {stamp}")
                data[second] = (float(opened), float(high), float(low), float(close))
            out[kind] = dict(rows=data, contract=contracts[0])
    return out


def aggregate(data, phase):
    """{bar end second: (open, high, low, close, native rows)} for bars covering [end-60, end)."""
    bars = {}
    for second in sorted(data):
        if not FIRST_ROW <= second < LAST_ROW:
            continue
        end = (second - phase) // 60 * 60 + phase + 60
        opened, high, low, close = data[second]
        if end not in bars:
            bars[end] = [opened, high, low, close, 1]
        else:
            bar = bars[end]
            bar[1], bar[2], bar[3], bar[4] = max(bar[1], high), min(bar[2], low), close, bar[4] + 1
    return bars


def history(day, native, phase):
    """Consecutive 60 s bars at one phase. A minute without a native row stays missing; nothing is filled."""
    index = aggregate(native["index"]["rows"], phase)
    future = aggregate(native["future"]["rows"], phase)
    first = (FIRST_ROW - phase + 59) // 60 * 60 + phase + 60      # first bar wholly after 12:30:00
    ends = list(range(first, LAST_ROW + 1, 60))
    midnight = datetime.fromisoformat(day)
    nan = [float("nan")] * 4
    bars = [dict(end=(midnight + timedelta(seconds=e)).isoformat(),
                 s=list(index[e][:4]) if e in index else nan,
                 f=list(future[e][:4]) if e in future else nan) for e in ends]
    return ends, bars, index, future


def cues(signal, ends, bars):
    out = []
    for i, end in enumerate(ends):
        reason, reading = C.verdict(signal, bars, i)
        if reason == "passed":
            out.append((end, reading.direction))
    return out


def tape_of(index, day):
    import minute_inputs as M
    M.data8.L7.L5.install()
    tape = M.session(index, day)
    return {int(m) * 60: (tape.x[i].tolist(), tape.f[i, :4].tolist()) for i, m in enumerate(tape.minute)}


def parity():
    source = C.read(C.SIM / "2026-11-28-expiry-en564" / "roster.json")["source"]
    out = {}
    for index, days in DATES.items():
        for day in days:
            native = native_rows(source, index, day)
            _, _, spot, future = history(day, native, 0)
            minute = tape_of(index, day)
            count = Counter()
            for end in range(WINDOW[0], WINDOW[1] + 1, 60):
                if end not in minute:
                    count["tape_missing"] += 1
                    continue
                reference_spot, reference_future = minute[end]
                if end in spot and spot[end][4] == 60:
                    count["index_complete"] += 1
                    count["index_complete_ohlc_equal"] += bool(
                        np.allclose(spot[end][:4], reference_spot, rtol=0, atol=1e-9))
                if end in spot:
                    count["index_observed"] += 1
                    count["index_observed_close_equal"] += abs(spot[end][3] - reference_spot[3]) <= 1e-9
                if end in future:
                    count["future_observed"] += 1
                    count["future_close_equal"] += abs(future[end][3] - reference_future[3]) <= 1e-9
                    count["future_ohlc_equal"] += bool(
                        np.allclose(future[end][:4], reference_future, rtol=0, atol=1e-9))
            index_share = count["index_complete_ohlc_equal"] / max(1, count["index_complete"])
            future_share = count["future_close_equal"] / max(1, count["future_observed"])
            admitted = (count["index_complete"] >= MIN_COMPLETE_MINUTES
                        and index_share >= MIN_INDEX_COMPLETE_OHLC and future_share >= MIN_FUTURE_CLOSE)
            out[f"{index}-{day}"] = dict(counts=dict(count), index_complete_ohlc_share=index_share,
                                         future_close_share=future_share, admitted=admitted,
                                         future_contract=native["future"]["contract"])
    return dict(family="EN597", stage="phase-0 parity against the minute tape",
                limits=dict(index_complete_ohlc=MIN_INDEX_COMPLETE_OHLC, future_close=MIN_FUTURE_CLOSE,
                            complete_minutes=MIN_COMPLETE_MINUTES, window="bars ending 13:00-15:00"),
                dates=out)


def polled(signal, ends, bars, period, lag=1):
    """{(bar end, side): first poll second that saw it} for a poller aligned to multiples of `period`."""
    verdicts = {}
    for i, end in enumerate(ends):
        reason, reading = C.verdict(signal, bars, i)
        if reason == "passed":
            verdicts[end] = reading.direction
    seen = {}
    for now in range(WINDOW[0], WINDOW[1], period):
        known = [e for e in ends if e + lag <= now]
        if known and known[-1] in verdicts:
            seen.setdefault((known[-1], verdicts[known[-1]]), now)
    return seen


def clusters(by_phase):
    """Same-side cues from any phase, linked while consecutive cue ends are at most 60 s apart."""
    ordered = sorted((end, side, phase) for phase, items in by_phase.items() for end, side in items)
    groups = []
    for side in (1, -1):
        run = []
        for end, s, phase in (item for item in ordered if item[1] == side):
            if run and end - run[-1][0] > 60:
                groups.append((side, run))
                run = []
            run.append((end, phase))
        if run:
            groups.append((side, run))
    return groups


def run(parity_path):
    source = C.read(C.SIM / "2026-11-28-expiry-en564" / "roster.json")["source"]
    admitted = {k for k, v in C.read(Path(parity_path))["dates"].items() if v["admitted"]}
    signal, _ = C.pure_signal()
    table_counts = C.source_counts()
    per_date, episodes, delays = {}, [], {1: Counter(), 10: Counter(), 60: Counter()}
    same_sets = Counter()
    for index, days in DATES.items():
        for day in days:
            key = f"{index}-{day}"
            if key not in admitted:
                continue
            native = native_rows(source, index, day)
            by_phase = {}
            for phase in PHASES:
                ends, bars, _, _ = history(day, native, phase)
                by_phase[phase] = cues(signal, ends, bars)
                if phase == 0:
                    seen = {p: polled(signal, ends, bars, p) for p in delays}
                    for p, found in seen.items():
                        for (end, _), now in found.items():
                            delays[p][now - end] += 1
                    same_sets["1s_equals_10s"] += set(seen[1]) == set(seen[10])
                    same_sets["1s_equals_60s"] += set(seen[1]) == set(seen[60])
                    same_sets["dates"] += 1
            minute_tape = [(m * 60, d) for m, d in table_counts[index]["dates"][day]["e032"]]
            found = clusters(by_phase)
            for side, items in found:
                phases = sorted({p for _, p in items})
                first_zero = min((e for e, p in items if p == 0), default=None)
                episodes.append(dict(date=key, side=side, phases=phases, first_end=min(e for e, _ in items),
                                     earlier_than_phase0_seconds=(None if first_zero is None
                                                                  else first_zero - min(e for e, _ in items))))
            per_date[key] = dict(cues={str(p): [[e, d] for e, d in by_phase[p]] for p in PHASES},
                                 minute_tape_cues=[list(c) for c in minute_tape],
                                 phase0_equals_minute_tape=by_phase[0] == minute_tape)
    spread = Counter(len(e["phases"]) for e in episodes)
    return dict(
        family="EN597", admitted_dates=len(per_date),
        phase0_equals_minute_tape_dates=sum(v["phase0_equals_minute_tape"] for v in per_date.values()),
        polling=dict(same_cue_sets=dict(same_sets),
                     first_seen_delay_seconds={str(p): {str(k): v for k, v in sorted(c.items())}
                                               for p, c in delays.items()}),
        per_phase={str(p): dict(cues=sum(len(v["cues"][str(p)]) for v in per_date.values()),
                                dates=sum(bool(v["cues"][str(p)]) for v in per_date.values()))
                   for p in PHASES},
        union=dict(episodes=len(episodes), dates=len({e["date"] for e in episodes}),
                   seen_by_phase0=sum(0 in e["phases"] for e in episodes),
                   missed_by_phase0=sum(0 not in e["phases"] for e in episodes),
                   dates_silent_at_phase0_but_not_elsewhere=len(
                       {e["date"] for e in episodes} - {k for k, v in per_date.items() if v["cues"]["0"]}),
                   number_of_phases_seeing_an_episode={str(k): v for k, v in sorted(spread.items())}),
        episodes=episodes, per_date=per_date)


if __name__ == "__main__":
    if sys.argv[1] == "parity":
        C.write_new(Path(sys.argv[2]), parity())
    else:
        C.write_new(Path(sys.argv[3]), run(sys.argv[2]))
    print("written", sys.argv[-1])
