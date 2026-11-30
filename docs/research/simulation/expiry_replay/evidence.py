"""Typed session identity and five-level TR01 received-depth evidence."""
from dataclasses import dataclass
from datetime import date, datetime
from functools import lru_cache
from hashlib import file_digest
from math import isfinite
from pathlib import Path
import json

from . import recorder
from .protection import RESERVED, allow_digest, allow_session

import numpy as np

IST = 19_800
DAY = 86_400


@dataclass(frozen=True)
class Calendar:
    first_bar: int = 556
    last_bar: int = 900
    entry_open: int = 13 * 3600
    entry_end: int = 15 * 3600
    flat: int = 15 * 3600 + 13 * 60
    last_sale: int = 15 * 3600 + 14 * 60

    def __post_init__(self):
        clocks = (self.entry_open, self.entry_end, self.flat, self.last_sale)
        if not 0 <= clocks[0] < clocks[1] <= clocks[2] < clocks[3] < DAY:
            raise ValueError("Invalid entry and liquidation clocks")
        if not 0 < self.first_bar <= self.last_bar < DAY // 60:
            raise ValueError("Invalid completed-bar range")

    @classmethod
    def late_expiry(cls):
        """Opt-in 15:00-15:30 calendar for an expiring contract (cash-settlement studies).

        Decisions run through 15:28:00 (`entry_end` is exclusive, so 15:29:00); `flat` is the
        clock where management ends and the position settles; the last fill is a bar that
        starts by 15:29:59. Existing calendars and their defaults are not changed.
        """
        return cls(first_bar=555, last_bar=914, entry_open=15 * 3600, entry_end=15 * 3600 + 29 * 60,
                   flat=15 * 3600 + 29 * 60, last_sale=15 * 3600 + 29 * 60 + 59)


@dataclass(frozen=True)
class Tariff:
    fixed: int
    buy_rate: float
    sell_rate: float
    lot: int
    label: str
    # Opt-in cash settlement of an exercised long option: a rate on its intrinsic value
    # (dated STT plus exchange and regulatory charges) and a fixed brokerage in paise. An
    # option that expires worthless costs nothing. Zero defaults leave every book unchanged.
    exercise_rate: float = 0.0
    exercise_fixed: int = 0

    def __post_init__(self):
        if type(self.fixed) is not int or self.fixed < 0 or type(self.lot) is not int or self.lot <= 0:
            raise ValueError("Use valid integer paise and lot units")
        if not all(isfinite(rate) and 0 <= rate <= 1
                   for rate in (self.buy_rate, self.sell_rate, self.exercise_rate)):
            raise ValueError("Invalid variable fee rate")
        if type(self.exercise_fixed) is not int or not 0 <= self.exercise_fixed <= self.fixed:
            raise ValueError("Exercise brokerage is whole paise, within the per-order fixed charge")
        if not self.label.strip():
            raise ValueError("State the tariff evidence or proxy")

    def variable(self, premium, buy):
        return round(premium * (self.buy_rate if buy else self.sell_rate))

    def all(self, premium, buy):
        return self.fixed + self.variable(premium, buy)

    def exercise(self, intrinsic):
        """Total cost of cash settlement for an intrinsic value in paise; zero when worthless."""
        return self.exercise_fixed + round(intrinsic * self.exercise_rate) if intrinsic > 0 else 0


@dataclass(frozen=True)
class Settlement:
    """Official cash-settlement index value of an expiring contract, in paise, with its source."""

    price_paise: int
    source: str

    def __post_init__(self):
        if type(self.price_paise) is not int or self.price_paise <= 0 or not self.source.strip():
            raise ValueError("State the settlement value in whole paise and where it comes from")


@dataclass(frozen=True)
class File:
    path: Path
    sha256: str

    def verify(self):
        allow_digest(self.sha256)
        with self.path.open("rb") as handle:
            actual = file_digest(handle, "sha256").hexdigest()
        allow_digest(actual)
        if actual != self.sha256:
            raise ValueError(f"Evidence hash mismatch: {self.path.name}")


@dataclass(frozen=True)
class Session:
    date: str
    underlying: str
    index_name: str
    future_token: int
    lot_units: int
    tick_paise: int
    strike_increment: int
    otm_strikes: int
    calendar: Calendar
    tariff: Tariff
    packet: File | None
    instruments: File
    export_manifest: File
    exposure: str = "EXPOSED"
    format: str = "tr01-npz-v1"
    allow_partial: bool = False

    def __post_init__(self):
        if self.format not in ("tr01-npz-v1", "tr01-kite-full-v1") or (
            (self.packet is not None) != (self.format == "tr01-npz-v1")
        ):
            raise ValueError("Specify NPZ packets or a sealed raw recorder manifest")
        if date.fromisoformat(self.date).isoformat() != self.date or self.underlying not in ("NIFTY", "SENSEX"):
            raise ValueError("Invalid session identity")
        dimensions = (self.lot_units, self.tick_paise, self.strike_increment, self.otm_strikes, self.future_token)
        if any(type(n) is not int or n <= 0 for n in dimensions) or self.lot_units != self.tariff.lot:
            raise ValueError("Invalid dated instrument units")
        if self.exposure not in ("EXPOSED", "PROSPECTIVE"):
            raise ValueError("Declare outcome exposure")

    def verify_files(self, *, allow_prospective=False):
        allow_session(self, allow_prospective)
        self.instruments.verify()
        self.export_manifest.verify()
        if self.packet is not None:
            self.packet.verify()

    @classmethod
    def read(cls, path):
        path = Path(path)
        row = json.loads(path.read_text(encoding="utf-8"))
        for key in ("packet", "instruments", "export_manifest"):
            file = row.get(key)
            row[key] = File(path.parent / file["path"], file["sha256"]) if file else None
        return cls(**(row | {"calendar": Calendar(**row["calendar"]), "tariff": Tariff(**row["tariff"])}))


@dataclass(frozen=True, slots=True)
class Quote:
    token: int
    packet: int
    recv: float
    exch: int
    bid: tuple
    ask: tuple
    trade: float


def levels(prices, sizes, reverse, tick):
    by_price = {}
    for price, size in zip(prices, sizes, strict=True):
        if size == 0:
            continue
        if not isfinite(price) or price <= 0 or not isfinite(size) or size <= 0 or int(size) != size:
            raise ValueError("Invalid populated depth level")
        paise = round(float(price) * 100)
        if paise <= 0 or paise % tick or abs(paise / 100 - price) > max(1e-5, abs(price) * 1e-7):
            raise ValueError("Price is off the dated tick")
        by_price[paise] = by_price.get(paise, 0) + int(size)
    return tuple(sorted(by_price.items(), reverse=reverse))


def usable(q):
    return q is not None and bool(q.bid and q.ask)


class Tape:
    """Validated session in local exchange-day seconds, keyed by token."""

    fidelity = "RECEIVED_DEPTH_PROXY"

    def __init__(self, spec, *, allow_prospective=False):
        spec.verify_files(allow_prospective=allow_prospective)
        self.spec = spec
        self.raw = {}
        all_rows = [json.loads(line) for line in spec.instruments.path.read_text(encoding="utf-8").splitlines()
                    if line.strip()]
        selected = {}
        for row in all_rows:
            token = int(row["token"])
            kind = row["type"]
            same_underlying = row["underlying"] == spec.underlying
            if kind in ("CE", "PE"):
                if not same_underlying or row["expiry"] != spec.date:
                    continue
                if row["lot_size"] != spec.lot_units or abs(row["tick_size"] * 100 - spec.tick_paise) > 1e-6:
                    raise ValueError("Catalogue lot or tick differs from the session manifest")
                if not isfinite(row["strike"]) or row["strike"] <= 0:
                    raise ValueError("Bad option strike in catalogue")
            elif not (kind == "INDEX" and row["underlying"] == spec.index_name
                      or kind == "FUT" and same_underlying and token == spec.future_token):
                continue
            if token <= 0 or token in selected:
                raise ValueError("Invalid or duplicate registered instrument token")
            selected[token] = row
        if spec.packet is None:
            self._load_store(recorder.decode(spec.export_manifest, selected, allow_partial=spec.allow_partial),
                             selected)
        else:
            with np.load(spec.packet.path, allow_pickle=False) as store:
                self._load_store(store, selected)
        indices = [t for t, row in self.meta.items() if row["type"] == "INDEX"]
        self.options = {t: row for t, row in self.meta.items() if row["type"] in ("CE", "PE")}
        if len(indices) != 1 or spec.future_token not in self.raw or not self.options:
            raise ValueError("Missing index, declared future or same-expiry option evidence")
        self.spot, self.future = indices[0], spec.future_token
        self.registration = {token: raw["registered"] for token, raw in self.raw.items()}
        self.row = lru_cache(maxsize=120_000)(self.row)
        self.completed_bars = lru_cache(maxsize=8)(self.completed_bars)

    def coverage(self):
        cal = self.spec.calendar

        def count(t, start, end):
            raw = self.raw[t]
            low, high = np.searchsorted(raw["recv"], [start, end], side="left")
            return int(raw["valid"][low:high].sum())

        return dict(index_receipts=count(self.spot, cal.entry_open, cal.entry_end),
                    future_receipts=count(self.future, cal.entry_open, cal.entry_end),
                    option_series_with_entry_receipts=sum(
                        bool(count(t, cal.entry_open, cal.entry_end)) for t in self.options),
                    option_series_with_tail=sum(
                        bool(count(t, cal.flat, cal.last_sale)) for t in self.options))

    def _load_store(self, store, selected):
        self.meta = {token: m for token, m in selected.items() if f"{token}_recv" in store}
        for token, row in self.meta.items():
            self.raw[token] = self._load(store, token, row)

    def _load(self, store, token, row):
        fields = ("recv", "exch", "ltp")
        if row["type"] in ("CE", "PE"):
            fields += ("bp", "bq", "ap", "aq")
        q = {key: store[f"{token}_{key}"] for key in fields}
        n = len(q["recv"])
        if any(q[key].shape != (n,) for key in fields[:3]) or any(
            q[key].shape != (n, 5) for key in fields[3:]
        ):
            raise ValueError("Bad TR01 array dimensions")
        if q["recv"].dtype.kind not in "iu" or q["exch"].dtype.kind not in "iu":
            raise ValueError("TR01 requires integer unix receipt and exchange clocks")
        local_recv = q["recv"] + IST * 10**9
        local_exch = q["exch"] + IST
        epoch = (date.fromisoformat(self.spec.date) - date(1970, 1, 1)).days
        if np.any(local_recv // (DAY * 10**9) != epoch) or np.any(q["recv"][1:] < q["recv"][:-1]):
            raise ValueError("Receipt is off-session or out of received order")
        added = datetime.fromisoformat(row["added_at"])
        if (added.date().isoformat() != self.spec.date or added.utcoffset() is None
                or added.utcoffset().total_seconds() != IST):
            raise ValueError("Registration clock is not from this local session")
        q["registered"] = added.hour * 3600 + added.minute * 60 + added.second + added.microsecond / 1e6
        q["recv"] = (local_recv % (DAY * 10**9)) / 1e9
        exch_day = local_exch // DAY
        q["exch"] = local_exch % DAY
        age = q["recv"] - q["exch"]
        q["valid"] = (exch_day == epoch) & (age >= 0) & (age <= 2) & (q["recv"] >= q["registered"])
        return q

    def row(self, token, k):
        raw = self.raw[token]
        if not 0 <= k < len(raw["recv"]) or not raw["valid"][k]:
            return None
        tick = self.spec.tick_paise
        bid = levels(raw["bp"][k], raw["bq"][k], True, tick) if token in self.options else ()
        ask = levels(raw["ap"][k], raw["aq"][k], False, tick) if token in self.options else ()
        if bid and ask and bid[0][0] > ask[0][0]:
            return None
        return Quote(token, k, float(raw["recv"][k]), int(raw["exch"][k]), bid, ask, float(raw["ltp"][k]))

    def at(self, token, now, strict=False):
        k = int(np.searchsorted(self.raw[token]["recv"], now, side="left" if strict else "right")) - 1
        row = self.row(token, k)
        return row if row is not None and now - row.exch <= 2 else None

    def events(self, token, first, last):
        lo, hi = np.searchsorted(self.raw[token]["recv"], [first, last], side="left")
        for k in range(lo, hi):
            if (row := self.row(token, k)) is not None:
                yield row

    def recent_bars(self, token, at, width, count):
        if type(width) is not int or not 0 < width <= 3600 or type(count) is not int or not 0 < count <= 7200:
            raise ValueError("Declare bounded received snapshot intervals")
        last = int(at) // width * width
        return self._bars(token, range(last - (count - 1) * width, last + 1, width), width)

    def completed_bars(self, token, through):
        """Only construct minute samples completed through the requested clock."""
        first = self.spec.calendar.first_bar * 60
        last = min(self.spec.calendar.last_bar, through // 60) * 60
        return {end // 60: bar for end, bar in self._bars(token, range(first, last + 1, 60), 60).items()}

    def _bars(self, token, ends, width):
        raw = self.raw[token]
        out = {}
        for cut in ends:
            lo, hi = np.searchsorted(raw["recv"], [cut - width, cut], side="left")
            mask = raw["valid"][lo:hi] & np.isfinite(raw["ltp"][lo:hi]) & (raw["ltp"][lo:hi] > 0)
            stamps = raw["recv"][lo:hi][mask]
            prices = raw["ltp"][lo:hi][mask]
            if len(stamps) >= (1 if width == 1 else 2) and max(np.diff(np.r_[cut - width, stamps, cut])) <= min(width, 5):
                out[cut] = (float(prices[0]), float(max(prices)), float(min(prices)), float(prices[-1]))
        return out
