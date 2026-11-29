"""EN575 recomputation written a second time from PROPOSAL-R2 sections 4.2-4.5.

Imports no scorer, probe source, estimand or engine code. It reads each mixed
snapshot with sqlite3 after checking its committed hash. Same author as the
scorer, so it catches coding errors, not a shared misreading of the rules.

    python -B recompute575.py D0 <out.json>              against witness574 and d0-575
    python -B recompute575.py T1 <out.json> <score.json> against the one T1 score
"""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import mean
import json
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
OPEN_START = 9 * 3600 + 15 * 60                 # 33300
T_FIRST, T_LAST = 46801, 53999                  # 13:00:01 and 14:59:59
CLOCK_COUNT = T_LAST - T_FIRST + 1


def raw_date(key, expected_sha):
    path = HERE / "_local" / "mixed" / f"{key}.sqlite"
    if sha256(path.read_bytes()).hexdigest() != expected_sha:
        raise ValueError(f"Snapshot differs from the register: {key}")
    minute_open, minute_close, legs, early = {}, {}, {}, set()
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        for kind, strike, side, stamp, o, h, l, c, volume in db.execute(
                "SELECT kind, strike, opt, datetime, open, high, low, close, volume FROM candles"):
            if min(o, h, l, c) <= 0 or not (l <= min(o, c) and max(o, c) <= h):
                continue
            start = int(stamp[11:13]) * 3600 + int(stamp[14:16]) * 60 + int(stamp[17:19])
            if kind == "index":
                minute_open[start], minute_close[start] = o, c
            elif volume is not None and volume > 0:
                legs.setdefault((strike, side), {})[start + 1] = c         # keyed by bar end
                if start < OPEN_START + 60:
                    early.add((strike, side))
    return minute_open[OPEN_START], minute_close, legs, early


def underlying(opening, legs, early):
    both = [k for k in {k for k, _ in early} if (k, "CE") in early and (k, "PE") in early]
    strike = sorted(both, key=lambda k: (abs(round(k * 100) - round(opening * 100)), k))[0]
    calls, puts = legs[strike, "CE"], legs[strike, "PE"]
    u = {}
    for e in range(OPEN_START, 16 * 3600):
        c = calls[e] if e in calls else calls.get(e - 1)
        p = puts[e] if e in puts else puts.get(e - 1)
        if c is not None and p is not None:
            u[e] = strike + c - p
    return strike, u


def probes_of(u, opening):
    box = live = last = None          # box = (selected_at, high, low, atr)
    locked_until, found = 0, []
    for t in range(T_FIRST, T_LAST + 1):
        if live and t - live["at"] > 120:
            live = None
        if live is None and t >= locked_until and (t - T_FIRST) % 60 == 0:
            parts = [[u[e] for e in range(t - 660 + 60 * j, t - 600 + 60 * j) if e in u] for j in range(11)]
            box = None
            if min(map(len, parts)) >= 48:
                total = 0
                for j in range(1, 11):
                    top, bottom, before = max(parts[j]), min(parts[j]), parts[j - 1][-1]
                    total += max(top - bottom, abs(top - before), abs(bottom - before))
                recent = sum(parts[6:], [])
                if max(recent) > min(recent):
                    box = (t, max(recent), min(recent), total / 10)
        if t - 1 not in u:
            continue
        price, earlier, last = u[t - 1], last, (t, u[t - 1])
        if live:
            if t - earlier[0] > 5:
                live = None
            elif (price <= live["edge"] if live["side"] > 0 else price >= live["edge"]) and price != earlier[1]:
                live["ret"] = t
                live["day"] = 1 if price > opening else -1
                live = None
            continue
        if not box or not earlier or t < locked_until or earlier[0] < box[0] or t - earlier[0] > 5:
            continue
        reach = max(0.05, 0.25 * box[3])
        for side, edge in ((1, box[1]), (-1, box[2])):
            if side * (earlier[1] - edge) <= reach < side * (price - edge):
                live = dict(at=t, side=side, edge=edge, atr=box[3], ret=None, day=None)
                found.append(live)
                locked_until, box = t + 120, None
                break
    return found


def change(closes, t, horizon=480):
    begin = (t - 1) // 60 * 60
    if begin not in closes or begin + horizon not in closes:
        return None
    return closes[begin + horizon] - closes[begin]


def one_date(opening, closes, u):
    found = probes_of(u, opening)
    back = [p for p in found if p["ret"]]
    atrs = sorted(p["atr"] for p in back)
    scale = atrs[len(atrs) // 2] if atrs else None

    def side_at(t):
        return None if t - 1 not in u else (1 if u[t - 1] > opening else -1)

    signed = {}
    for t in range(T_FIRST, T_LAST + 1):
        side, delta = side_at(t), change(closes, t)
        if side is not None and delta is not None:
            signed[t] = side * delta
    base = [signed[t] for t in range(T_FIRST, T_LAST + 1, 60) if t in signed]
    null = mean(base) if base else None
    cues = [(p["ret"], p["day"]) for p in back if p["day"] != p["side"]]
    with_day = [(p["ret"], p["day"]) for p in back if p["day"] == p["side"]]

    def per_date(rows):
        ys = [side * change(closes, t) for t, side in rows if change(closes, t) is not None]
        return None if not ys else mean(ys) - null

    # pullback control
    pool = {t: (side_at(t) * (u[t - 1] - u[t - 121]), signed[t]) for t in signed if t - 121 in u}
    order = sorted(r for r, _ in pool.values())
    cuts = [order[len(order) * q // 5] for q in (1, 2, 3, 4)] if order else []
    group = {t: sum(r >= cut for cut in cuts) for t, (r, _) in pool.items()}
    differences = []
    for t, _ in cues:
        if t in pool:
            others = [pool[x][1] for x in pool if group[x] == group[t] and abs(x - t) > 60]
            if others:
                differences.append(pool[t][1] - mean(others))
    points = per_date(cues)
    return dict(
        probes=[[p["at"], p["side"], p["ret"], p["day"], None if not p["ret"] else p["day"] != p["side"]]
                for p in found],
        x=None if points is None else points / scale, points=points, with_day_points=per_date(with_day),
        pullback_x=mean(differences) / scale if differences else None,
        cue_offsets=[t - T_FIRST for t, _ in cues], signed=signed, null=null, scale=scale,
        continuation=[p["side"] * change(closes, p["ret"]) for p in back if change(closes, p["ret"]) is not None])


def shuffle_p(dates, observed, draws):
    rng, beat = Random(20261128), 0
    ready = [(d["cue_offsets"], d["signed"], d["null"], d["scale"]) for _, d in sorted(dates.items())
             if d["x"] is not None]
    for _ in range(draws):
        total = []
        for offsets, signed, null, scale in ready:
            move_by = rng.randrange(CLOCK_COUNT)
            ys = [signed[c] for o in offsets if (c := T_FIRST + (o + move_by) % CLOCK_COUNT) in signed]
            if ys:
                total.append((mean(ys) - null) / scale)
        beat += mean(total) >= observed - 1e-12
    return (1 + beat) / (draws + 1)


def recompute(cohort, draws):
    register = json.loads((HERE / "session-register.json").read_text(encoding="utf-8"))["sessions"]
    dates = {}
    for key, row in sorted(register.items()):
        if row["cohort"] != cohort:
            continue
        opening, closes, legs, early = raw_date(key, row["database_sha256"])
        strike, u = underlying(opening, legs, early)
        dates[key.split("-", 1)[1]] = one_date(opening, closes, u) | dict(strike=strike)
    xs = [d["x"] for _, d in sorted(dates.items()) if d["x"] is not None]
    pb = [d["pullback_x"] for _, d in sorted(dates.items()) if d["pullback_x"] is not None]
    moves = [y for d in dates.values() for y in d["continuation"]]
    totals = dict(breaks=sum(len(d["probes"]) for d in dates.values()),
                  returns=sum(bool(p[2]) for d in dates.values() for p in d["probes"]),
                  counter_day=sum(p[4] is True for d in dates.values() for p in d["probes"]))
    headline = dict(T=mean(xs), p_one_sided=shuffle_p(dates, mean(xs), draws),
                    T_without_top2=mean(sorted(xs)[:-2]), T_pb=mean(pb), dates=len(xs),
                    cues=sum(len(d["cue_offsets"]) for d in dates.values()))
    extras = dict(continuation_share=sum(y > 0 for y in moves) / len(moves), continuation_mean=mean(moves),
                  with_day_points=mean(d["with_day_points"] for d in dates.values()
                                       if d["with_day_points"] is not None))
    return dates, totals, headline, extras


def differences(cohort, dates, totals, headline, extras, other):
    """Compare against the Day-0 receipts or the T1 score receipt."""
    bad = []

    def same(name, a, b, tolerance=1e-9):
        if a is None or b is None or abs(a - b) > tolerance:
            bad.append(dict(field=name, scorer=b, recompute=a))

    if cohort == "D0":
        witness = json.loads((HERE / "witness574.json").read_text(encoding="utf-8"))["days"]
        theirs_probes = {d: [p[:5] for p in row["probes"]] for d, row in witness.items()}
        result = other["result"]
    else:
        theirs_probes = {d: row["probes"] for d, row in other["dates"].items()}
        result = other["contrasts"]
        if sorted(other["dates"]) != sorted(dates):
            bad.append(dict(field="date roster"))
    for date, row in dates.items():
        mine = [[a, s, r, day, c] for a, s, r, day, c in row["probes"]]
        if mine != theirs_probes.get(date):
            bad.append(dict(field=f"probes {date}", recompute=len(mine), scorer=len(theirs_probes.get(date) or [])))
        if row["x"] is not None:
            same(f"x {date}", row["x"], result["per_date"].get(date, {}).get("atr"))
            if row["pullback_x"] is not None:
                same(f"pullback x {date}", row["pullback_x"], result["per_date"][date]["pullback_atr"])
        if cohort == "T1" and row["strike"] != other["dates"][date]["strike"]:
            bad.append(dict(field=f"strike {date}"))
    same("T", headline["T"], result["primary"]["atr"]["mean"])
    same("p", headline["p_one_sided"], result["placebo"]["p_one_sided"], 1e-12)
    same("T without top two", headline["T_without_top2"], result["primary"]["atr"]["without_top2"])
    same("T_pb", headline["T_pb"], result["pullback"]["atr"]["mean"])
    same("cues", headline["cues"], result["primary"]["cues"], 0)
    every = result["all_returns"]["480"]
    same("continuation share", extras["continuation_share"], every["share_continuing"])
    same("continuation mean", extras["continuation_mean"], every["mean_points"])
    same("with-day points", extras["with_day_points"], result["with_day"]["points"]["mean"])
    return bad


if __name__ == "__main__":
    cohort, out = sys.argv[1], Path(sys.argv[2]).resolve()
    if cohort not in ("D0", "T1") or out.exists():
        raise SystemExit("D0 or T1 only, and the output must be new")
    source = Path(sys.argv[3]).resolve() if cohort == "T1" else HERE / "d0-575.json"
    other = json.loads(source.read_text(encoding="utf-8"))
    dates, totals, headline, extras = recompute(cohort, 5000 if cohort == "D0" else 10000)
    bad = differences(cohort, dates, totals, headline, extras, other)
    report = dict(cohort=cohort, compared_with=source.name, compared_sha256=sha256(source.read_bytes()).hexdigest(),
                  totals=totals, headline=headline, extras=extras, mismatches=bad,
                  per_date={d: dict(strike=r["strike"], x=r["x"], pullback_x=r["pullback_x"],
                                    cues=len(r["cue_offsets"])) for d, r in dates.items()})
    with out.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(report, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(cohort, "totals", totals, "| headline",
          {k: round(v, 4) if isinstance(v, float) else v for k, v in headline.items()})
    print("mismatches against", source.name, len(bad), bad[:6])
