"""Reviewed R-S source. Reads only the shared completed-bar view."""
from dataclasses import dataclass, field
from decimal import Decimal
from math import isfinite

from docs.research.simulation.expiry_replay.engine import Intent, reserve

MORNING, MIDDAY, AFTERNOON, END = 34200, 39600, 46800, 54000
WINDOWS = {"morning": (MORNING, MIDDAY), "midday": (MIDDAY, AFTERNOON),
           "afternoon": (AFTERNOON, END), "all-day": (MORNING, END)}
RIGHT = {1: "CE", -1: "PE"}


def minute_features(view, mode):
    """Eleven segments ending exactly one second before this view."""
    end = view.clock - 1
    left = end - 660
    native = view.recent(view.spot, 659, 1)
    segments = [[] for _ in range(11)]
    for b in native:
        j = (b.start - left) // 60
        if 0 <= j < 11 and b.end <= end:
            segments[j].append(b)
    rows = []
    for j, bars in enumerate(segments):
        start = left + 60 * j
        if mode == "STRICT":
            valid = len(bars) == 60
        else:
            valid = (len(bars) >= 54 and bars[0].start <= start + 5
                     and bars[-1].end >= start + 58
                     and all(b.start - a.start <= 5 for a, b in zip(bars, bars[1:])))
        if not valid:
            return None
        rows.append((max(b.high for b in bars), min(b.low for b in bars), bars[-1].close,
                     len(bars), bars[0].start, bars[-1].end,
                     max(b.start - a.start for a, b in zip(bars, bars[1:]))))
    h = max(x[0] for x in rows[-5:])
    low = min(x[1] for x in rows[-5:])
    atr = sum(max(hi - lo, abs(hi - p[2]), abs(lo - p[2]))
              for p, (hi, lo, *_) in zip(rows, rows[1:])) / 10
    return dict(high=h, low=low, atr=atr, k=max(.05, .25 * atr), segments=rows)


def fresh_trade(view, token):
    if token is None:
        return None
    bars = view.recent(token, 5, 1)
    return next((b for b in reversed(bars) if view.clock - b.observed_end <= 5
                 and b.volume is not None and isfinite(b.volume) and b.volume > 0), None)


def limit_of(bar, tick):
    if bar is None:
        return None
    value = int(Decimal(str(bar.close)) * 101 // tick) * tick
    return value if value > 0 else None


def contract_menu(view, spot, fee, allowance, increment):
    candidates = {1: [], -1: []}
    for token, meta in view.options.items():
        bound = limit_of(fresh_trade(view, token), view.tick)
        if bound is not None:
            side = 1 if meta["type"] == "CE" else -1
            strike = meta["strike"]
            candidates[side].append((abs(strike - spot), strike, token, bound))
    chosen = {}
    routes = {"near": {}, "out": {}, "in": {}}
    for side, rows in candidates.items():
        rows.sort()
        if not rows:
            continue
        chosen[side] = rows[0]
        routes["near"][side] = rows[0]
        for row in rows:
            distance = side * (row[1] - spot)
            if increment and 0 < distance <= 4 * increment:
                routes["out"].setdefault(side, row)
            if distance <= 0:
                routes["in"].setdefault(side, row)
    selected = {name: {side: row[2] for side, row in rows.items()
                        if reserve(1, row[3], fee) + fee.fixed <= allowance}
                for name, rows in routes.items()}
    distances = {side: side * (row[1] - spot) / increment if increment else None
                 for side, row in chosen.items()}
    same = len(chosen) == 2 and chosen[1][1] == chosen[-1][1]
    return selected, dict(spot=spot, candidate_counts={s: len(v) for s, v in candidates.items()},
                          chosen=chosen, signed_distance=distances, same_strike=same,
                          near=bool(chosen) and bool(increment)
                          and all(abs(x) <= 2 for x in distances.values()),
                          increment=increment)


@dataclass
class Retest:
    mode: str
    fee: object
    increment: int | None
    start: int = AFTERNOON
    end: int = END
    refresh: int = 60
    allowance: int = 1_000_000
    emit: str = "return"
    setups: list = field(default_factory=list)
    events: list = field(default_factory=list)
    setup: dict | None = None
    active: dict | None = None
    previous: tuple | None = None
    locked: int = 0

    def _emit(self, view, episode, rule, side, *, now=False, route="near"):
        token = episode["routes"][route].get(side)
        mark = fresh_trade(view, token)
        ceiling = limit_of(mark, view.tick) if now else episode["ceilings"][route].get(side)
        if not token or not ceiling:
            return
        intent = Intent(token, ceiling, f"{rule}:{episode['break']}",
                        anchor=episode["break"], boundary=episode["edge"], direction=side,
                        entry_deadline=min(episode["break"] + 120, self.end))
        latest = view.latest(token, 1)
        fresh = latest is not None and latest.end == view.clock - 1
        self.events.append(dict(clock=view.clock, rule=rule, intent=intent, execution_fresh=fresh))
        return intent if self.emit == rule else None

    def _on_active(self, view, close, gap):
        ep = self.active
        t = view.clock
        if gap > 5 or t > ep["break"] + 120:
            ep["end_state"] = "GAP" if gap > 5 else "EXPIRED"
            ep["end_clock"] = t
            self.active = None
            return
        if gap != 1:
            ep["missing"] = True
            ep["run"] = 0
        distance = ep["side"] * (close - ep["edge"])
        chosen = []
        if "return" not in ep:
            if distance <= 0 and close != self.previous[1]:
                ep["return"] = t
                ep["return_price"] = close
                ep["acceptance"] = ("UNDETERMINED_GAP" if ep["missing"] else
                                    "ACCEPTED" if ep["accepted"] else "NOT_ACCEPTED_COMPLETE")
                for rule in ("return", "trend" if ep["trend"] else "nontrend", ep["acceptance"]):
                    chosen.append(self._emit(view, ep, rule, ep["side"]))
                chosen.append(self._emit(view, ep, "opposite", -ep["side"], now=True))
                for route in ("out", "in"):
                    chosen.append(self._emit(view, ep, route, ep["side"], route=route))
            else:
                ep["run"] = ep["run"] + 1 if distance > ep["k"] else 0
                ep["accepted"] |= ep["run"] >= 3
        if "return" in ep and "failure" not in ep and distance <= -ep["k"] and t < ep["break"] + 120:
            ep["failure"] = t
            ep["failure_price"] = close
            chosen.append(self._emit(view, ep, "failure_same", ep["side"], now=True))
            chosen.append(self._emit(view, ep, "failure_opposite", -ep["side"], now=True))
            self.active = None
        return next((value for value in chosen if value is not None), None)

    def __call__(self, view):
        t = view.clock
        if not self.start < t < self.end:
            return
        latest = view.latest(view.spot, 1)
        if self.active is not None and t > self.active["break"] + 120:
            self.active.update(end_state="EXPIRED", end_clock=t)
            self.active = None
        if (t - 1 - self.start) % self.refresh == 0 and self.active is None:
            self.setup = None
            if t >= self.locked:
                feat = minute_features(view, self.mode)
                if feat is not None and feat["high"] > feat["low"] and latest is not None:
                    routes, menu = contract_menu(view, latest.close, self.fee, self.allowance, self.increment)
                    self.setup = dict(clock=t, features=feat, routes=routes, menu=menu)
                    self.setups.append(self.setup)
        if latest is None or latest.end != t - 1:
            return
        previous = self.previous
        if previous is None:
            self.previous = t, latest.close
            return
        gap = t - previous[0]
        result = None
        if self.active is not None:
            result = self._on_active(view, latest.close, gap)
        elif self.setup is not None and t >= self.locked and gap <= 5 and previous[0] >= self.setup["clock"]:
            feat = self.setup["features"]
            for side, edge in ((1, feat["high"]), (-1, feat["low"])):
                k = feat["k"]
                if side * (previous[1] - edge) <= k < side * (latest.close - edge):
                    closes = [segment[2] for segment in feat["segments"]]
                    travel = sum(abs(b - a) for a, b in zip(closes, closes[1:]))
                    displacement = closes[-1] - closes[0]
                    ep = dict(break_price=latest.close, prior_price=previous[1], side=side,
                              edge=edge, k=k, setup=self.setup, routes=self.setup["routes"],
                              trend=bool(travel and abs(displacement)/travel >= .60 and side * displacement > 0),
                              ceilings={route: {d: limit_of(fresh_trade(view, token), view.tick)
                                                 for d, token in rights.items()}
                                        for route, rights in self.setup["routes"].items()},
                              accepted=False, run=1, missing=False, expiry=min(t+120, self.end))
                    ep["break"] = t
                    self.active, self.locked, self.setup = ep, t + 120, None
                    self.events.append(dict(clock=t, rule="episode", episode=ep))
                    result = self._emit(view, ep, "first", side)
                    break
        self.previous = t, latest.close
        return result


def make_bar_entry(parameters):
    return Retest(**parameters)
