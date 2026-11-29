"""How often would the frozen four-part direction rule pass on a new sample?

Planning arithmetic from already-scored per-date values only (Day 0 and T1).
No SENSEX or C1 price or outcome is read.

For each dispersion shape the per-date (x, pullback x) pairs are centred, a true
effect is added (pullback effect = 0.8 x effect, the Day-0 ratio .364/.453), and
n dates are resampled. The rule is T > 0, one-sided p <= .05, T without its two
largest dates > 0 and T_pb > 0. The placebo p is APPROXIMATED by a one-sample t
test (critical value 1.674); the registered test is the circular-shift placebo.

    python -B gate_power.py <out.json>
"""
import json
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "2026-11-28-expiry-en574"
EFFECTS = {"none": 0.0, "T1 estimate": 0.205, "half Day-0": 0.227, "full Day-0": 0.453}
SIZES = {"SENSEX, about 57 cue dates": 57, "SENSEX if only 45 cue dates": 45,
         "sealed days, about 41 cue dates": 41}
DRAWS, SEED, CRITICAL = 20000, 20261129, 1.674


def pairs(per_date):
    rows = [(v["atr"], v["pullback_atr"]) for v in per_date.values()
            if v.get("atr") is not None and v.get("pullback_atr") is not None]
    mx, mp = st.mean(x for x, _ in rows), st.mean(p for _, p in rows)
    return [(x - mx, p - mp) for x, p in rows]


def rates(pool, n, effect, rng):
    four = three_parts = 0
    for _ in range(DRAWS):
        sample = rng.choices(pool, k=n)
        xs = [x + effect for x, _ in sample]
        mean = st.fmean(xs)
        pullback = st.fmean(p + 0.8 * effect for _, p in sample)
        significant = mean > 0 and mean / (st.stdev(xs) / n ** 0.5) >= CRITICAL
        robust = st.fmean(sorted(xs)[:-2]) > 0
        four += significant and robust and pullback > 0
        three_parts += significant and pullback > 0
    return dict(four_part_rule=round(four / DRAWS, 3), p_and_pullback_only=round(three_parts / DRAWS, 3))


def main(out):
    day0 = json.loads((RESULTS / "d0-575.json").read_text(encoding="utf-8"))["result"]["per_date"]
    t1 = json.loads((RESULTS / "EN575-results.json").read_text(encoding="utf-8"))["contrasts"]["per_date"]
    report = dict(scope="Planning arithmetic on Day-0 and T1 per-date values. t-test stands in for the placebo.",
                  draws=DRAWS, seed=SEED, shapes={})
    rng = random.Random(SEED)
    for shape, per_date in (("Day-0 spread", day0), ("T1 spread", t1)):
        pool = pairs(per_date)
        report["shapes"][shape] = dict(
            dates=len(pool), sd=round(st.stdev(x for x, _ in pool), 3),
            sizes={label: {name: rates(pool, n, effect, rng) for name, effect in EFFECTS.items()}
                   for label, n in SIZES.items()})
    x = {d: v["atr"] for d, v in t1.items() if v.get("atr") is not None}
    report["t1_split"] = {
        label: dict(dates=len(v), mean=round(st.mean(v), 3), median=round(st.median(v), 3))
        for label, v in (("before 2024-11-20", [a for d, a in x.items() if d < "2024-11-20"]),
                         ("from 2024-11-20", [a for d, a in x.items() if d >= "2024-11-20"]))}
    register = json.loads((HERE.parent / "2026-11-28-expiry-en574-plan" / "cohort-register.json")
                          .read_text(encoding="utf-8"))["cohorts"]
    sx = set(register["S1_SENSEX_replication"])
    report["sensex_days_shared_with"] = {name: len(sx & set(dates)) for name, dates in sorted(register.items())
                                         if name not in ("S1_SENSEX_replication", "never_open")}
    text = json.dumps(report, indent=1, sort_keys=True) + "\n"
    with open(out, "x", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1])
