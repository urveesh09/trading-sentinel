"""EN572 causal native directional changes and registered minute-close shadow."""
from dataclasses import dataclass, field

from docs.research.simulation.expiry_replay.engine import Intent
from retest import AFTERNOON, END, contract_menu, fresh_trade, limit_of, minute_features

SEED = 12*3600+50*60


@dataclass
class Changes:
    mode: str
    fee: object
    increment: int | None
    width: int = 1
    events: list = field(default_factory=list)
    feature: dict | None = None
    seed: float | None = None
    extreme: float | None = None
    direction: int = 0
    delta: float | None = None
    previous: int | None = None

    def __call__(self, view):
        t = view.clock
        if t < SEED-59 or t >= END:
            return
        if t % 60 == 1:
            self.feature = minute_features(view, self.mode)
        if t < SEED or self.width == 60 and t % 60 != 1:
            return
        bar = view.latest(view.spot, 1)
        if self.width == 60:
            # The last observed close of a complete/registered clock minute.
            if self.feature is None:
                return
            close = self.feature["segments"][-1][2]
        else:
            if bar is None or bar.end != t-1:
                return
            close = bar.close
        max_gap = 5 if self.width == 1 else 60
        if self.previous is not None and t-self.previous > max_gap:
            self.seed, self.extreme, self.direction, self.delta = None, None, 0, None
        self.previous = t
        if self.seed is None:
            if self.feature is not None:
                self.seed = close
                self.delta = max(.05, self.feature["atr"])
            return
        if not self.direction:
            if abs(close-self.seed) >= self.delta:
                self.direction = 1 if close > self.seed else -1
                self.extreme = close
            return
        if self.direction*(close-self.extreme) > 0:
            self.extreme = close
            return
        if self.direction*(self.extreme-close) < self.delta:
            return
        old_delta, old_extreme = self.delta, self.extreme
        direction = self.direction = -self.direction
        self.extreme = close
        self.delta = max(.05, self.feature["atr"]) if self.feature is not None else None
        if self.delta is None:
            self.seed, self.direction = None, 0
        if t < AFTERNOON:
            return
        selected, menu = contract_menu(view, close, self.fee, 1_000_000, self.increment)
        event = dict(clock=t, direction=direction, delta=old_delta, extreme=old_extreme,
                     close=close, menu=menu, cues={})
        for rule, d in (("change", direction), ("change_opposite", -direction)):
            token = selected["near"].get(d)
            bound = limit_of(fresh_trade(view, token), view.tick)
            if bound:
                latest = view.latest(token, 1)
                event["cues"][rule] = dict(clock=t, execution_fresh=latest.end == t-1,
                    intent=Intent(token, bound, f"{rule}:{t}", anchor=t, direction=d, entry_deadline=END))
        self.events.append(event)


def match(native, shadow):
    """Report same-side confirmations within 60s; alias uses exact executable cues."""
    pairs = []
    used = set()
    for row in native:
        candidates = [(abs(other["clock"]-row["clock"]), other["clock"], i)
                      for i, other in enumerate(shadow) if i not in used
                      and other["direction"] == row["direction"] and abs(other["clock"]-row["clock"]) <= 60]
        if candidates:
            _, clock, i = min(candidates)
            used.add(i)
            pairs.append((row["direction"], row["clock"], clock, clock-row["clock"]))
    def exact(events):
        return {(r["direction"], x["clock"], k, x["intent"].token, x["intent"].limit)
                for r in events for k, x in r["cues"].items() if x["execution_fresh"]}
    first = lambda e: sorted(e)[:6]
    a, b = exact(native), exact(shadow)
    return dict(pairs=pairs, native=len(native), minute=len(shadow), exact=len(a&b),
                union=len(a|b), first_six_equal=first(a) == first(b))
