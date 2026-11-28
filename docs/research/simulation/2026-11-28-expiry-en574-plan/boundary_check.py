"""Post-R2 resolution evidence (D0 only; no orders, no P&L). Run after the reviewed derivation, which
it imports and does not change.

R2-M1  Is the :01 minute-boundary fill effect also a source artifact? Second-of-minute distribution of
       parity cues; primary estimand and excess without cues at seconds 0-5; S1 entry gap without them.
H6     Calibrate the stamp lag-correlation test used for SENSEX (and, per R2-M2, T1): does the index
       minute change between consecutive stored closes track U over [s, s+60) rather than [s-60, s)?
"""
from collections import Counter
from hashlib import sha256
import json

import derivation_diagnostics as dd

T0, T1 = dd.T0, dd.T1


def correlation(pairs):
    xs, ys = [a for a, _ in pairs], [b for _, b in pairs]
    mx, my = dd.mean(xs), dd.mean(ys)
    cross = sum((x - mx) * (y - my) for x, y in pairs)
    return cross / (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** .5


def main():
    _, episodes, context = dd.section_d()
    cues = [(day, e) for day in dd.NIFTY_DATES for e in episodes[day]["episodes"] if e["return"] is not None]
    seconds = {name: Counter(e["return"] % 60 for _, e in cues if keep(e))
               for name, keep in (("all_returns", lambda e: True), ("counter_day", lambda e: e["counter_day"]))}
    clustering = {name: dict(cues=sum(c.values()), at_seconds_0_to_5=sum(c[s] for s in range(6)),
                             share_0_to_5=round(sum(c[s] for s in range(6)) / sum(c.values()), 3),
                             uniform_share=0.1, by_ten_second_bin=[sum(c[s] for s in range(a, a + 10))
                                                                   for a in range(0, 60, 10)])
                  for name, c in seconds.items()}

    # primary estimand with and without boundary-second cues, same null and scale as section D
    atrs = {}
    for day in dd.NIFTY_DATES:
        found = [x["atr"] for x in dd.probes(context[day]["synth"], 48) if "return" in x]
        if found:                                # a date without returns has no cue and no scale
            atrs[day] = sorted(found)[len(found) // 2]

    def value(day, t):
        c = context[day]
        if t - 1 not in c["synth"]:
            return None
        f = dd.minute_forward(c["mins"], t, 480)
        return None if f is None else (1 if c["synth"][t - 1] > c["day_open"] else -1) * f

    estimand = {}
    for label, keep in (("all_counter_day_cues", lambda t: True), ("excluding_seconds_0_to_5", lambda t: t % 60 > 5)):
        scaled, points, used = [], [], 0
        for day in dd.NIFTY_DATES:
            got = [value(day, e["return"]) for d, e in cues if d == day and e["counter_day"] and keep(e["return"])]
            got = [x for x in got if x is not None]
            if not got:
                continue
            null = [value(day, t) for t in range(T0 + 1, T1, 60)]
            excess = dd.mean(got) - dd.mean([x for x in null if x is not None])
            used += len(got)
            points.append(excess)
            scaled.append(excess / atrs[day])
        estimand[label] = dict(cues=used, atr=dd.date_stats(scaled), points=dd.date_stats(points))

    gaps = {}
    for delay in (.25, 3.0):
        for label, keep in (("all", lambda t: True), ("excluding_seconds_0_to_5", lambda t: t % 60 > 5)):
            got = []
            for day, e in cues:
                if not e["counter_day"] or not keep(e["return"]):
                    continue
                c, t = context[day], e["return"]
                tape, token = c["tape"], c["tokens"]["CE" if e["day_direction"] > 0 else "PE"]
                bar = dd.BarView(tape, t, 1, True).latest(token, 1)
                if bar is None or bar.end != t - 1 or not (bar.volume and bar.volume > 0):
                    continue
                for _, nxt in tape.openings(token, t + delay, t + delay + 2):
                    if nxt.start > t:
                        got.append(nxt.open - bar.close)
                        break
            gaps[f"{delay}s|{label}"] = dict(entries=len(got), mean_rupees_per_unit=round(dd.mean(got), 4))

    stamp = {}
    pairs = {"stamp_is_start": [], "stamp_is_end": []}
    for day in dd.NIFTY_DATES:
        c = context[day]
        mins, U = c["mins"], c["synth"]
        for s in range(T0, 54420 + 1, 60):
            if s not in mins or s - 60 not in mins:
                continue
            change = mins[s][1] - mins[s - 60][1]
            if s in U and s + 60 in U:
                pairs["stamp_is_start"].append((change, U[s + 60] - U[s]))
            if s in U and s - 60 in U:
                pairs["stamp_is_end"].append((change, U[s] - U[s - 60]))
    for name, got in pairs.items():
        stamp[name] = dict(minutes=len(got), correlation=round(correlation(got), 3))

    result = dict(scope="D0 only; resolution of review R2 items; not part of the reviewed derivation",
                  cue_clock_seconds=clustering, primary_estimand=estimand, s1_entry_gap=gaps,
                  stamp_lag_correlation_D0=stamp)
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"
    (dd.HERE / "boundary-check.json").write_text(text, encoding="utf-8", newline="\n")
    print(sha256(text.encode()).hexdigest())
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
