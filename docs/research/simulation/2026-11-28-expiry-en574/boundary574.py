"""EN574 condition C3: reproduce boundary-check.json on Day 0. Diagnostic only.

Written from the resolution text and the planner's result file; boundary_check.py
was not opened. The seconds 0-5 exclusion is never adopted into any rule.

    python -B boundary574.py <out.json>
"""
from math import sqrt
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3]), str(HERE)]

from estimand import excess, load_day, report  # noqa: E402
from s1_policy import s1_intent  # noqa: E402
from sessions574 import PLAN, manifests  # noqa: E402
from docs.research.simulation.expiry_replay.bars import BarView  # noqa: E402
from docs.research.simulation.expiry_replay.engine import Settings  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new  # noqa: E402

DELAYS = (0.25, 3.0)


def at_boundary(clock):
    return clock % 60 <= 5


def kept(day):
    return [(t, d) for t, d in day.counter() if not at_boundary(t)]


def entry_gap(tape, probe, delay):
    """Next-eligible print's open minus the decision close, rupees a unit. None without a print."""
    view = BarView(tape, probe["returned"], 1, True)
    intent = s1_intent(view, probe)
    if intent is None:
        return None
    arrival = view.clock + delay
    expiry = min(arrival + Settings(delay).ttl, intent.entry_deadline, tape.spec.calendar.flat)
    for _, bar in tape.openings(intent.token, arrival, expiry):
        if bar.start > view.clock:
            return bar.open - view.latest(intent.token).close
    return None


def correlation(pairs):
    xs, ys = zip(*pairs)
    mx, my = mean(xs), mean(ys)
    top = sum((x - mx) * (y - my) for x, y in pairs)
    return top / sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))


STAMP_MINUTES = range(13 * 3600, 15 * 3600 + 7 * 60 + 1, 60)


def stamp_pairs(day):
    """Minute-close changes against U changes under each stamp reading.

    The resolution gives no minute window. 13:00-15:07, the window of the option
    stamp test, is the one that reproduces the planner's 4,805 and 4,807 minutes;
    13:00-14:59 gave 4,516 and 4,518 with 0.916 and 0.056.
    """
    start, end = [], []
    for s in STAMP_MINUTES:
        now, before = day.minutes.get(s), day.minutes.get(s - 60)
        if now is None or before is None:
            continue
        change = now - before
        u = day.series
        if s + 60 in u and s in u:
            start.append((change, u[s + 60] - u[s]))
        if s in u and s - 60 in u:
            end.append((change, u[s] - u[s - 60]))
    return start, end


def clock_table(clocks):
    return dict(cues=len(clocks), at_seconds_0_to_5=sum(map(at_boundary, clocks)),
                share_0_to_5=round(sum(map(at_boundary, clocks)) / len(clocks), 3),
                by_ten_second_bin=[sum(t % 60 // 10 == b for t in clocks) for b in range(6)])


def run():
    days, gaps = [], {(d, x): [] for d in DELAYS for x in ("all", "excluding_seconds_0_to_5")}
    start, end = [], []
    for date, path in manifests("D0"):
        day, tape = load_day(date, path)
        days.append(day)
        for probe in day.returns:
            if not probe["counter_day"]:
                continue
            for delay in DELAYS:
                gap = entry_gap(tape, probe, delay)
                if gap is None:
                    continue
                gaps[delay, "all"].append(gap)
                if not at_boundary(probe["returned"]):
                    gaps[delay, "excluding_seconds_0_to_5"].append(gap)
        a, b = stamp_pairs(day)
        start += a
        end += b
    return dict(
        scope="D0 only; condition C3 reproduction; the exclusion is never adopted",
        target_sha256=digest(PLAN / "boundary-check.json"),
        cue_clock_seconds=dict(
            counter_day=clock_table([t for d in days for t, _ in d.counter()]),
            all_returns=clock_table([p["returned"] for d in days for p in d.returns])),
        primary_estimand=dict(
            all_counter_day_cues=report(excess(days, type(days[0]).counter)),
            excluding_seconds_0_to_5=report(excess(days, kept))),
        s1_entry_gap={f"{delay}s|{name}": dict(
            entries=len(rows), mean_rupees_per_unit=mean(rows),
            mean_no_better_than_last_print=mean(max(g, 0) for g in rows),
            mean_favourable=mean(max(-g, 0) for g in rows)) for (delay, name), rows in gaps.items()},
        stamp_lag_correlation_D0=dict(
            stamp_is_start=dict(correlation=correlation(start), minutes=len(start)),
            stamp_is_end=dict(correlation=correlation(end), minutes=len(end))))


def compare(mine, theirs, path=""):
    """Every number in the planner's file must match at that file's rounding."""
    misses, checked = [], 0
    if isinstance(theirs, dict):
        for key, value in theirs.items():
            if key in ("scope", "uniform_share"):
                continue
            found, count = compare(mine[key], value, f"{path}/{key}")
            misses, checked = misses + found, checked + count
    elif isinstance(theirs, list):
        for i, value in enumerate(theirs):
            found, count = compare(mine[i], value, f"{path}/{i}")
            misses, checked = misses + found, checked + count
    else:
        text = repr(theirs)
        places = len(text.split(".")[1]) if "." in text else 0
        checked = 1
        if round(mine, places) != theirs:
            misses = [(path, theirs, mine)]
    return misses, checked


if __name__ == "__main__":
    result = run()
    target = read(PLAN / "boundary-check.json")
    cue = result["primary_estimand"]
    view = dict(result, primary_estimand={name: dict(
        cues=row["cues"], atr=row["atr"], points=row["points"]) for name, row in cue.items()})
    misses, checked = compare(view, target)
    result["comparison"] = dict(numbers_checked=checked,
                                mismatches=[dict(field=f, planner=a, tester=b) for f, a, b in misses])
    write_new(Path(sys.argv[1]).resolve(), result)
    print("C3 numbers checked", checked, "| mismatches", len(misses))
    for miss in misses[:20]:
        print(" ", miss)
    for key, row in result["s1_entry_gap"].items():
        print(" ", key, row["entries"], round(row["mean_rupees_per_unit"], 4),
              round(row["mean_no_better_than_last_print"], 4), round(row["mean_favourable"], 4))
