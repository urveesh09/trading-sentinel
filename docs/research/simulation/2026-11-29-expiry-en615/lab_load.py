"""The only reader of 2019-22 prices: roster dates, index and front future, full key."""
from contextlib import closing

import numpy as np

import lab_roster as Roster
import lab_rules as Rules
from common615 import RESEARCH
from docs.research.simulation.expiry_replay.workflow import digest

OPEN_MINUTE = 9 * 60 + 15
QUERY = f"select substr(datetime,12), open, high, low, close from candles where {Roster.KEY} order by datetime"


def slot_of(stamp):
    hours, minutes, seconds = (int(x) for x in stamp.split(":"))
    if seconds:
        raise ValueError("Off-grid minute stamp " + stamp)
    return hours * 60 + minutes - OPEN_MINUTE


def valid(bar):
    opened, high, low, close = bar
    return (all(v is not None and np.isfinite(v) and v > 0 for v in bar)
            and low <= min(opened, close) and max(opened, close) <= high)


def build(day, raw, step=Rules.STEP):
    """raw = {"index": {slot: (o, h, l, c)}, "future": {...}} -> one lab Day."""
    arrays = {kind: np.full((Rules.SLOTS, 4), np.nan) for kind in ("index", "future")}
    for kind, rows in raw.items():
        for slot, bar in rows.items():
            if 0 <= slot < Rules.SLOTS and valid(bar):
                arrays[kind][slot] = bar
    index, future = arrays["index"], arrays["future"]
    minute = np.arange(Rules.FIRST_END, Rules.FIRST_END + Rules.SLOTS)
    return Rules.Day(day, step, minute, index[:, 0], index[:, 3], future, Rules.noise_of(future[:, 3]))


class Lab:
    """Reads only the dates it was given, only from mirrors whose hashes match the roster."""

    def __init__(self, roster, allowed):
        self.rows = {r["day"]: r for r in roster["dates"]}
        self.mirrors = roster["mirrors"]
        self.allowed = frozenset(allowed)
        for day in self.allowed:
            Roster.check_day(day)
            if not self.rows[day]["admitted"]:
                raise PermissionError("Not admitted by the roster: " + day)
        for name, sealed in self.mirrors.items():
            if digest(RESEARCH / name) != sealed["sha256"]:
                raise ValueError("Mirror differs from the roster: " + name)
        self.read_dates = set()

    def raw(self, day):
        if day not in self.allowed:
            raise PermissionError("This run is not allowed to read " + day)
        lo, hi = Roster.check_day(day)
        row = self.rows[day]
        out = {}
        for kind, expiry, names in (("index", "", row["index_mirrors"]),
                                    ("future", row["front_expiry"], row["future_mirrors"])):
            merged = {}
            for name in names:
                with closing(Roster.connect(name)) as conn:
                    found = conn.execute(QUERY, (kind, expiry, lo, hi)).fetchall()
                for stamp, *bar in found:
                    slot = slot_of(stamp)
                    if merged.setdefault(slot, tuple(bar)) != tuple(bar):
                        raise ValueError(f"Mirrors disagree {kind} {day} {stamp}")
            out[kind] = {s: bar for s, bar in merged.items() if 0 <= s < Rules.SLOTS}
        self.read_dates.add(day)
        return out
