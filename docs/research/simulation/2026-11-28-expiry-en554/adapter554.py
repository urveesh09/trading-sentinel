"""Dated NIFTY received-depth adapter for the EN554-EN563 study.

The frozen EN516 quotes46.Tape hard-codes one date, universe, lot, tick and
calendar. It is not edited. Every one of those units is a DatedSpec field
here, checked against the dated instrument catalogue before any quote is
decoded. Reserved prospective sessions are refused.
"""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from functools import lru_cache
from math import isfinite
from pathlib import Path
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = HERE.with_name("2026-11-28-expiry-en516")
PARENT = HERE.with_name("2026-11-28-expiry-en553")
if str(PRIOR) not in sys.path:
    sys.path.insert(0, str(PRIOR))
from common46 import ROOT, ROUND45, git, oid, read, sha, write  # noqa: E402
from quotes46 import Quote  # noqa: E402  (a pure field container)

RESERVED = frozenset({("NIFTY", "2026-11-23"), ("SENSEX", "2026-11-19")})
IST_SECONDS = 19_800


@dataclass(frozen=True)
class Calendar:
    first_bar: int = 556
    last_bar: int = 900
    entry_open: int = 13 * 3600
    entry_end: int = 15 * 3600
    flat: int = 15 * 3600 + 13 * 60
    last_sale: int = 15 * 3600 + 14 * 60


@dataclass(frozen=True)
class Tariff:
    """Archived proxy. Actual broker charges are not verified."""
    label: str
    fixed: int
    buy_rate: float
    sell_rate: float


@dataclass(frozen=True)
class DatedSpec:
    date: str
    underlying: str
    index_name: str
    lot_units: int
    tick_paise: int
    strike_increment: int
    otm_strikes: int
    packet: str
    packet_sha256: str
    instruments: str
    export_manifest: str
    calendar: Calendar
    tariff: Tariff
    exposed: bool

    def public(self):
        """Serializable identity without machine-specific parent folders."""
        value = asdict(self)
        for key in ("packet", "instruments", "export_manifest"):
            value[key] = Path(value[key]).name
        return value


def guard_scope(spec):
    if spec.underlying != "NIFTY":
        raise ValueError("The EN554 adapter is NIFTY-only; another index is a new hypothesis")
    if (spec.underlying, spec.date) in RESERVED:
        raise PermissionError("Reserved prospective session; owner instruction required")


def nov17():
    """The one registered received-depth expiry, with its archived tariff proxy."""
    from reactive46 import fee_profile

    record = next(x for x in read(HERE.with_name("2026-11-27-expiry-en476") / "received43.json")["received"]
                  if x["date"] == "2026-11-17")
    meta = Path.home() / "sentinel-operations" / "tr01-export-20261118" / "2026-11-17"
    packet = HERE.with_name("2026-11-18-expiry-en41") / "_local" / record["path"]
    proxy = fee_profile()
    return DatedSpec(
        date="2026-11-17", underlying="NIFTY", index_name="NIFTY 50", lot_units=65,
        tick_paise=5, strike_increment=50, otm_strikes=4, packet=str(packet),
        packet_sha256=record["sha256"], instruments=str(meta / "instruments.jsonl"),
        export_manifest=str(meta / "manifest.json"), calendar=Calendar(),
        tariff=Tariff("ARCHIVED_NIFTY_PROXY", proxy.fixed, proxy.buy_rate, proxy.sell_rate),
        exposed=True)


def receipt(spec):
    digest = sha(Path(spec.packet))
    if digest != spec.packet_sha256:
        raise ValueError("Packet bytes differ from the registered receipt")
    return dict(packet=digest, instruments=sha(Path(spec.instruments)),
                exported_manifest=sha(Path(spec.export_manifest)))


def catalogue(spec):
    return [json.loads(line) for line in
            Path(spec.instruments).read_text(encoding="utf-8").splitlines() if line.strip()]


def verify_units(spec, rows):
    """Dated catalogue evidence supplies the physical units."""
    options = [m for m in rows if m["underlying"] == spec.underlying
               and m["type"] in ("CE", "PE") and m["expiry"] == spec.date]
    if not options:
        raise ValueError("No registered options for the dated expiry")
    if any(m["lot_size"] != spec.lot_units for m in options):
        raise ValueError("Dated lot differs from the specification")
    if any(round(m["tick_size"] * 100) != spec.tick_paise for m in options):
        raise ValueError("Dated option tick differs from the specification")
    strikes = sorted({float(m["strike"]) for m in options})
    gaps = {round(b - a, 6) for a, b in zip(strikes, strikes[1:])}
    if not gaps or min(gaps) != spec.strike_increment or any(g % spec.strike_increment for g in gaps):
        raise ValueError("Dated strike increment differs from the specification")
    return dict(options=len(options), strikes=len(strikes), lot=spec.lot_units,
                tick=spec.tick_paise / 100, increment=spec.strike_increment,
                lowest=strikes[0], highest=strikes[-1])


def levels(prices, sizes, reverse, tick):
    by_price = {}
    for price, size in zip(prices, sizes, strict=True):
        if not isfinite(price) or price <= 0 or size <= 0:
            continue
        paise = round(float(price) * 100)
        if paise % tick or abs(paise / 100 - price) > max(1e-5, abs(price) * 1e-7) or int(size) != size:
            raise ValueError("Invalid dated tick or depth")
        by_price[paise] = by_price.get(paise, 0) + int(size)
    return tuple(sorted(by_price.items(), reverse=reverse))


def ceiling(q, tick):
    """One-percent price protection, floored to the dated tick."""
    return (q.ask[0][0] * 101 // 100) // tick * tick


def usable(q):
    return q is not None and bool(q.bid and q.ask)


@dataclass(frozen=True)
class Fee:
    fixed: int
    buy_rate: float
    sell_rate: float
    lot: int

    def variable(self, premium, buy):
        return round(premium * (self.buy_rate if buy else self.sell_rate))

    def all(self, premium, buy):
        return self.fixed + self.variable(premium, buy)

    def buy_reserve(self, limit):
        premium = limit * self.lot
        return premium + self.all(premium, True)

    def reserve(self, limit):
        return self.buy_reserve(limit) + self.fixed

    def plus(self, paise):
        return replace(self, fixed=self.fixed + paise)


def fee_arms(spec):
    """base and the adaptive +5 rupee per order arm (the archived extra_fee)."""
    base = Fee(spec.tariff.fixed, spec.tariff.buy_rate, spec.tariff.sell_rate, spec.lot_units)
    return {"base": base, "extra_fee": base.plus(500)}


class Tape:
    """Registered same-day received snapshots, in local exchange-day seconds."""

    def __init__(self, spec):
        guard_scope(spec)
        rows = catalogue(spec)
        self.units = verify_units(spec, rows)
        self.spec = spec
        selected = {}
        for m in rows:
            kind = m["type"]
            if m["underlying"] == spec.underlying and (
                    kind in ("CE", "PE") and m["expiry"] == spec.date or kind == "FUT"):
                selected[int(m["token"])] = m
            elif kind == "INDEX" and m["underlying"] == spec.index_name:
                selected[int(m["token"])] = m
        self.raw = {}
        with np.load(spec.packet, allow_pickle=False) as store:
            self.meta = {token: m for token, m in selected.items() if f"{token}_recv" in store}
            for token, m in self.meta.items():
                prefix = f"{token}_"
                fields = (("recv", "exch", "ltp") if m["type"] in ("INDEX", "FUT")
                          else ("recv", "exch", "ltp", "bp", "bq", "ap", "aq"))
                q = {k: store[prefix + k] for k in fields}
                q["recv"] = ((q["recv"] + IST_SECONDS * 1_000_000_000) % 86_400_000_000_000) / 1e9
                valid_exch = q["exch"] > 0
                q["exch"] = (q["exch"] + IST_SECONDS) % 86400
                added = datetime.fromisoformat(m["added_at"])
                if added.date().isoformat() != spec.date or added.utcoffset().total_seconds() != IST_SECONDS:
                    raise ValueError("Registration clock is not the dated local session")
                q["registered"] = (added.hour * 3600 + added.minute * 60 + added.second
                                   + added.microsecond / 1e6)
                if not np.all(np.diff(q["recv"]) >= 0):
                    raise ValueError("Receipts are not in received order")
                age = q["recv"] - q["exch"]
                q["valid"] = valid_exch & (age >= 0) & (age <= 2) & (q["recv"] >= q["registered"])
                self.raw[token] = q
        self.spot, = [t for t, m in self.meta.items() if m["type"] == "INDEX"]
        self.future, = [t for t, m in self.meta.items() if m["type"] == "FUT"]
        self.options = {t: m for t, m in self.meta.items() if m["type"] in ("CE", "PE")}
        if not self.options or any(m["lot_size"] != spec.lot_units for m in self.options.values()):
            raise ValueError("Packet universe does not match the dated catalogue")

    @lru_cache(maxsize=120_000)
    def row(self, token, k):
        q = self.raw[token]
        if k < 0 or not q["valid"][k]:
            return None
        tick = self.spec.tick_paise
        bid = levels(q["bp"][k], q["bq"][k], True, tick) if token in self.options else ()
        ask = levels(q["ap"][k], q["aq"][k], False, tick) if token in self.options else ()
        if bid and ask and bid[0][0] > ask[0][0]:
            return None
        return Quote(token, k, float(q["recv"][k]), int(q["exch"][k]), bid, ask, float(q["ltp"][k]))

    def at(self, token, now, strict=False):
        k = int(np.searchsorted(self.raw[token]["recv"], now, side="left" if strict else "right")) - 1
        row = self.row(token, k)
        return row if row is not None and now - row.exch <= 2 else None

    def events(self, token, first, last):
        recv = self.raw[token]["recv"]
        lo, hi = np.searchsorted(recv, [first, last], side="left")
        for k in range(lo, hi):
            if (row := self.row(token, k)) is not None:
                yield row

    @lru_cache(maxsize=2)
    def completed_bars(self, token):
        q = self.raw[token]
        calendar = self.spec.calendar
        out = {}
        for minute in range(calendar.first_bar, calendar.last_bar + 1):
            cut = minute * 60
            lo, hi = np.searchsorted(q["recv"], [cut - 60, cut], side="left")
            mask = q["valid"][lo:hi] & np.isfinite(q["ltp"][lo:hi]) & (q["ltp"][lo:hi] > 0)
            stamps = q["recv"][lo:hi][mask]
            prices = q["ltp"][lo:hi][mask]
            # Received samples from both edges, with no gap longer than five seconds.
            if len(stamps) >= 2 and max(np.diff(np.r_[cut - 60, stamps, cut])) <= 5:
                out[minute] = [float(prices[0]), float(max(prices)), float(min(prices)), float(prices[-1])]
        return out
