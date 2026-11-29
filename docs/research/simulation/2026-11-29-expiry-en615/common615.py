"""Shared paths and date-level statistics for EN615-EN624. A date is the unit."""
from pathlib import Path
import math

import numpy as np

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
RESEARCH = SIM.parent
ROOT = RESEARCH.parents[1]
LOCAL = HERE / "_local"
PLAN_DIR = SIM / "2026-11-29-expiry-en615-plan"
GOVERNING = [PLAN_DIR / n for n in ("REVIEW_RESOLUTION.md", "CLAUDE_REVIEW_R1.md", "PROPOSAL.md")]
PROPOSAL_SHA256 = "0ddf6ed44930d84c9150aa7a30eb44bbfffc6a09d1fe51e4f700179fefb074af"
DRAWS = 10_000


def date_means(by_day):
    return {day: float(np.mean(v)) for day, v in sorted(by_day.items()) if len(v)}


def tstat(values):
    values = np.asarray(values, float)
    if len(values) < 2:
        return None
    sd = values.std(ddof=1)
    if not sd > 0:
        return None
    return float(values.mean() / (sd / math.sqrt(len(values))))


def resampled_means(values, seed, draws=DRAWS):
    values = np.asarray(values, float)
    rng = np.random.default_rng(seed)
    return values[rng.integers(0, len(values), (draws, len(values)))].mean(axis=1)


def boot_p(values, seed=617, draws=DRAWS):
    """One-sided: the share of resampled date means at or below zero."""
    if not len(values):
        return None
    return float((resampled_means(values, seed, draws) <= 0).mean())


def boot_interval(values, seed=617, draws=DRAWS, level=.95):
    if not len(values):
        return None
    tail = 100 * (1 - level) / 2
    return [float(x) for x in np.percentile(resampled_means(values, seed, draws), [tail, 100 - tail])]


def without_best_two(values):
    values = sorted(values)
    return float(np.mean(values[:-2])) if len(values) > 2 else None


def summarize_dates(by_day, seed=617):
    """{day: [cue values]} -> mean over dates of the within-date mean, with its checks."""
    means = date_means(by_day)
    values = list(means.values())
    years = {}
    for day, value in means.items():
        years.setdefault(day[:4], []).append(value)
    return dict(cues=sum(len(v) for v in by_day.values()), dates=len(values),
                mean=float(np.mean(values)) if values else None,
                sd=float(np.std(values, ddof=1)) if len(values) > 1 else None, t=tstat(values),
                by_year={y: dict(dates=len(v), cues=sum(len(by_day[d]) for d in means if d[:4] == y),
                                 mean=float(np.mean(v))) for y, v in sorted(years.items())},
                mean_without_best_two=without_best_two(values), p_bootstrap=boot_p(values, seed))
