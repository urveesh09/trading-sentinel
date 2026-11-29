"""Direction estimand of PROPOSAL-R2 section 4.5. No orders and no money.

Used for the Day-0 reproduction, the C3 and probe-origin diagnostics, and as the
EN575 scorer core. recompute575.py is written separately and imports none of this.

A move is read from one-minute index closes keyed by bar start. Probes and the
day direction come from the underlying series in the arithmetic the caller chose.
"""
from bisect import bisect_right
from dataclasses import dataclass
from math import sqrt
from pathlib import Path
from random import Random
from statistics import mean, median, stdev
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3]), str(HERE)]

from cpf import EXACT, FIRST_CLOCK, IEEE, LAST_CLOCK, day_direction, run_series  # noqa: E402
from s1_policy import s1_intent  # noqa: E402
from docs.research.simulation.expiry_replay.bars import BarView  # noqa: E402
from docs.research.simulation.expiry_replay.capital import Ledger  # noqa: E402
from docs.research.simulation.expiry_replay.cp_underlying import ParityBarTape, ParitySession  # noqa: E402
from docs.research.simulation.expiry_replay.engine import Settings, reserve  # noqa: E402

SPAN = LAST_CLOCK - FIRST_CLOCK + 1                  # 7,199 whole-second clocks
CLOCKS = range(FIRST_CLOCK, LAST_CLOCK + 1)
NULL_CLOCKS = range(FIRST_CLOCK, LAST_CLOCK + 1, 60)
SEED = 20261128


def reference_start(clock):
    """Start of the first one-minute bar that ends at or after the clock."""
    return (clock + 59) // 60 * 60 - 60


def move(minutes, clock, horizon=480):
    start = reference_start(clock)
    first, last = minutes.get(start), minutes.get(start + horizon)
    return None if first is None or last is None else last - first


@dataclass
class Day:
    """One date's inputs. series and opening share one unit; unit turns it into rupees."""

    date: str
    series: dict
    opening: float
    unit: float
    minutes: dict
    probes: list

    def __post_init__(self):
        self.returns = [p for p in self.probes if p["returned"] is not None]
        ranked = sorted(p["atr"] for p in self.returns)
        self.scale = ranked[len(ranked) // 2] if ranked else None      # upper median

    def counter(self):
        return [(p["returned"], p["day_direction"]) for p in self.returns if p["counter_day"]]

    def with_day(self):
        return [(p["returned"], p["day_direction"]) for p in self.returns if not p["counter_day"]]

    def direction(self, clock):
        value = self.series.get(clock - 1)
        return None if value is None else day_direction(value, self.opening)

    def signed(self, clock, direction, horizon=480):
        change = move(self.minutes, clock, horizon)
        return None if change is None or direction is None else direction * change

    def null_mean(self, horizon=480):
        """None when the date has no usable null clock, as when U stops before 13:00."""
        rows = [y for t in NULL_CLOCKS if (y := self.signed(t, self.direction(t), horizon)) is not None]
        return mean(rows) if rows else None


def load_day(date, path, arithmetic=IEEE, *, allow_prospective=False):
    """Engine tape, then the CPF source over its U series. Returns (Day, tape)."""
    tape = ParityBarTape(ParitySession.read(path), allow_prospective=allow_prospective)
    exact = arithmetic == EXACT
    series = {bar.end: round(bar.close * 100) if exact else bar.close for bar in tape.raw[tape.spot]}
    opening = tape.parity["open_paise" if exact else "open"]
    minutes = {bar.start: bar.close for bar in tape.raw[tape.minute]}
    return Day(date, series, opening, 0.01 if exact else 1, minutes,
               run_series(series, opening, arithmetic)), tape


def summary(values):
    """values: one number per date."""
    values = list(values)
    if not values:
        return dict(dates=0)
    spread = stdev(values) if len(values) > 1 else None
    return dict(dates=len(values), mean=mean(values), median=median(values),
                positive=sum(v > 0 for v in values), sd=spread,
                t=mean(values) / (spread / sqrt(len(values))) if spread else None,
                without_top2=mean(sorted(values)[:-2]) if len(values) > 2 else None)


def excess(days, cues_of, horizon=480):
    """Per date: mean cue y minus mean null y, in points and over the ATR scale."""
    rows = {}
    for day in days:
        ys = [y for t, d in cues_of(day) if (y := day.signed(t, d, horizon)) is not None]
        if ys:
            points = mean(ys) - day.null_mean(horizon)
            rows[day.date] = dict(cues=len(ys), points=points, atr=points / day.scale)
    return rows


def report(rows):
    return dict(cues=sum(r["cues"] for r in rows.values()),
                points=summary(r["points"] for r in rows.values()),
                atr=summary(r["atr"] for r in rows.values()))


def placebo(days, draws, observed, seed=SEED, horizon=480):
    """Circular within-day shift. Dates ascending; one randrange per date with a cue per draw."""
    tables = []
    for day in sorted(days, key=lambda d: d.date):
        cues = day.counter()
        if cues:
            ys = [day.signed(t, day.direction(t), horizon) for t in CLOCKS]
            tables.append(([t - FIRST_CLOCK for t, _ in cues], ys, day.null_mean(horizon), day.scale))
    random, values = Random(seed), []
    for _ in range(draws):
        per_date = []
        for offsets, ys, null, scale in tables:
            shift = random.randrange(SPAN)
            found = [y for i in offsets if (y := ys[(i + shift) % SPAN]) is not None]
            if found:
                per_date.append((sum(found) / len(found) - null) / scale)
        values.append(sum(per_date) / len(per_date))
    ranked = sorted(values)
    return dict(draws=draws, seed=seed, p_one_sided=(1 + sum(v >= observed for v in values)) / (draws + 1),
                placebo_mean=mean(values), placebo_quantiles={
                    q: ranked[min(draws - 1, int(q * draws))] for q in (0.05, 0.25, 0.5, 0.75, 0.95)})


def pullback(days, *, bins=5, lag=120, horizon=480):
    """Trailing-move matched excess T_pb and the cue-minus-bin recent-move gap in rupees."""
    rows, gaps = {}, []
    for day in days:
        pool = {}
        for t in CLOCKS:
            now, then = day.series.get(t - 1), day.series.get(t - 1 - lag)
            if now is None or then is None:
                continue
            direction = day.direction(t)
            y = day.signed(t, direction, horizon)
            if y is not None:
                pool[t] = (direction * (now - then), y)
        if not pool:
            continue
        ranked = sorted(r for r, _ in pool.values())
        cuts = [ranked[len(ranked) * q // bins] for q in range(1, bins)]
        members = [[] for _ in range(bins)]
        for t, (r, y) in pool.items():
            members[bisect_right(cuts, r)].append((t, r, y))
        values = []
        for t, _ in day.counter():
            if t not in pool:
                continue
            r, y = pool[t]
            others = [(r2, y2) for t2, r2, y2 in members[bisect_right(cuts, r)] if abs(t2 - t) > 60]
            if others:
                values.append(y - mean(v for _, v in others))
                gaps.append((r - mean(v for v, _ in others)) * day.unit)
        if values:
            points = mean(values)
            rows[day.date] = dict(cues=len(values), points=points, atr=points / day.scale)
    return rows, gaps


def quantiles(values, points=(0.1, 0.25, 0.5, 0.75, 0.9)):
    ranked, out = sorted(values), {}
    for q in points:
        position = q * (len(ranked) - 1)
        low = int(position)
        high = min(low + 1, len(ranked) - 1)
        out[q] = ranked[low] + (ranked[high] - ranked[low]) * (position - low)
    return out


def continuation(days, horizon=480):
    """All returns, signed by the break direction."""
    ys = [y for day in days for p in day.returns
          if (y := day.signed(p["returned"], p["side"], horizon)) is not None]
    return dict(cues=len(ys), share_continuing=sum(y > 0 for y in ys) / len(ys), mean_points=mean(ys))


def day_side(days, horizon=480):
    """Counter-day cues signed by the day direction."""
    ys = [y for day in days for t, d in day.counter() if (y := day.signed(t, d, horizon)) is not None]
    return dict(cues=len(ys), share_positive=sum(y > 0 for y in ys) / len(ys), mean_points=mean(ys))


def affordable(tape, probe):
    """S1 emits here and a fresh wallet could admit one lot at the ceiling."""
    intent = s1_intent(BarView(tape, probe["returned"], 1, True), probe)
    if intent is None:
        return False
    fee, cfg = tape.spec.tariff, Settings(0)
    bank = Ledger(cfg.opening, cfg.allowance, "FIFO_LOT", 1, fee.fixed, fee.label, tape.spec.underlying)
    return bank.can_buy("1", 1, reserve(1, intent.limit, fee))


def directional(days, draws, *, paid=None):
    """Contrasts A-D and the section 4.5 secondaries that need only direction inputs."""
    primary = excess(days, Day.counter)
    observed = report(primary)["atr"]["mean"]
    matched, gaps = pullback(days)
    deciles, decile_gaps = pullback(days, bins=10)
    out = dict(
        primary=report(primary), placebo=placebo(days, draws, observed),
        all_returns={h: continuation(days, h) for h in (180, 480, 900)},
        counter_day={h: day_side(days, h) for h in (180, 480, 900)},
        with_day=report(excess(days, Day.with_day)),
        horizons={h: report(excess(days, Day.counter, h)) for h in (180, 900)},
        pullback=report(matched) | dict(recent_move_gap_rupees=quantiles(gaps)),
        pullback_deciles=report(deciles) | dict(recent_move_gap_rupees=quantiles(decile_gaps)),
        pullback_300s_window=report(pullback(days, lag=300)[0]),
        sides={name: report(excess(days, lambda d, s=side: [
            (p["returned"], p["day_direction"]) for p in d.returns if p["counter_day"] and p["side"] == s]))
            for name, side in (("up_probe", 1), ("down_probe", -1))},
        per_date={date: row | dict(pullback_atr=matched.get(date, {}).get("atr"))
                  for date, row in primary.items()})
    if paid is not None:
        for name, wanted in (("paid_population", True), ("refused_by_paid_rule", False)):
            out[name] = report(excess(days, lambda d, w=wanted: [
                (p["returned"], p["day_direction"]) for p in d.returns
                if p["counter_day"] and paid[d.date, p["returned"]] == w]))
    return out
