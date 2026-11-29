"""Revision-2 planning odds after review R1 findings M1 and M2.

Same resampling as gate_power.py (which stays as reviewed). Two stand-ins for the
registered circular-shift placebo are shown: the one-sample t critical value, and
the OBSERVED placebo 95th percentile of the same spread rescaled by sqrt(41/n).
Both are approximations. Day-0 and T1 per-date values only; no SENSEX or sealed
price or outcome is read.

    python -B gate_power_r2.py <out.json>
"""
import json
import random
import statistics as st
import sys
from pathlib import Path

from gate_power import CRITICAL, DRAWS, EFFECTS, RESULTS, SEED, pairs

SIZES = {"SENSEX, 57 cue dates": 57, "SENSEX, 45 cue dates": 45, "sealed days, 41 cue dates": 41}
SHARE_2026 = 41 / 63


def passes(pool, n, effect, with_effect, critical_mean, rng):
    """Share of resamples passing all four parts; effect applies to with_effect of the n dates."""
    count = 0
    for _ in range(DRAWS):
        sample = rng.choices(pool, k=n)
        on = [effect if i < with_effect else 0.0 for i in range(n)]
        xs = [x + e for (x, _), e in zip(sample, on)]
        mean = st.fmean(xs)
        pullback = st.fmean(p + 0.8 * e for (_, p), e in zip(sample, on))
        limit = CRITICAL * st.stdev(xs) / n ** 0.5 if critical_mean is None else critical_mean
        count += mean > 0 and mean >= limit and st.fmean(sorted(xs)[:-2]) > 0 and pullback > 0
    return round(count / DRAWS, 3)


def positive(pool, n, effect, rng):
    return round(sum(st.fmean(x for x, _ in rng.choices(pool, k=n)) + effect > 0
                     for _ in range(DRAWS)) / DRAWS, 3)


def main(out):
    day0 = json.loads((RESULTS / "d0-575.json").read_text(encoding="utf-8"))["result"]
    t1 = json.loads((RESULTS / "EN575-results.json").read_text(encoding="utf-8"))["contrasts"]
    shapes = {"Day-0 spread": day0, "T1 spread": t1}
    report = dict(scope="Planning approximations from Day-0 and T1 per-date values.", draws=DRAWS,
                  seed=SEED, shapes={})
    rng = random.Random(SEED)
    for name, block in shapes.items():
        pool = pairs(block["per_date"])
        q95 = block["placebo"]["placebo_quantiles"]["0.95"]
        result = dict(observed_placebo_q95_at_41=round(q95, 4), sizes={})
        for label, n in SIZES.items():
            scaled = q95 * (41 / n) ** 0.5
            cases = {key: (value, n) for key, value in EFFECTS.items()}
            if label.startswith("SENSEX"):
                cases["full Day-0 on 2026 dates only"] = (EFFECTS["full Day-0"], round(n * SHARE_2026))
            result["sizes"][label] = {
                case: dict(placebo_scaled=passes(pool, n, effect, k, scaled, rng),
                           t_stand_in=passes(pool, n, effect, k, None, rng))
                for case, (effect, k) in cases.items()}
        sx = result["sizes"]["SENSEX, 57 cue dates"]
        sealed = result["sizes"]["sealed days, 41 cue dates"]
        result["both_pass_if_independent"] = {
            case: round(sx[case]["placebo_scaled"] * sealed[case]["placebo_scaled"], 4)
            for case in ("none", "T1 estimate")}
        result["twenty_2025_dates_show_T_above_zero"] = {
            case: positive(pool, 20, EFFECTS[case], rng) for case in ("none", "half Day-0", "full Day-0")}
        report["shapes"][name] = result
    text = json.dumps(report, indent=1, sort_keys=True) + "\n"
    with open(out, "x", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1])
