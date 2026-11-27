"""Declared ten-second trade-bar formats and an old-clock coverage audit."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
import sys

from common44 import HERE, OLD, PROPOSAL, ROOT, freeze, guard, read, sha, write

IST = timezone(timedelta(hours=5, minutes=30))
STEP = timedelta(seconds=10)
SOURCE = OLD / "native-support43.json"
KEY_COLUMNS = {"expiry", "strike", "datetime_ist", "open", "high", "low", "close", "volume",
               "missing_source_seconds", "invalid_volume_source_seconds"}
SCHEMAS = {
    "option": ("observed_source_seconds", "open_interest"),
    "opt": ("source_seconds", "oi"),
}


@dataclass(frozen=True)
class EvidenceBar:
    index: str
    expiry: date
    strike: Decimal
    right: str
    start: datetime
    end: datetime
    ohlc: tuple[Decimal, Decimal, Decimal, Decimal]
    volume: Decimal
    oi: Decimal | None
    observed: int
    missing: int
    invalid_volume: int
    file_hash: str
    line: int
    volume_unit: str = "UNVERIFIED"

    @property
    def key(self):
        return self.index, self.expiry.isoformat(), float(self.strike), self.right

    @property
    def complete(self):
        return self.observed == 10 and self.missing == self.invalid_volume == 0

    @property
    def values(self):
        return (self.ohlc, self.volume, self.oi, self.observed, self.missing, self.invalid_volume)


def schema(fields):
    for right, (seconds, oi) in SCHEMAS.items():
        if KEY_COLUMNS | {right, seconds, oi} <= set(fields):
            return right, seconds, oi
    return None


def parse(row, columns, source, fingerprint, line):
    right_col, count_col, oi_col = columns
    prefix, year, month, day, *_ = source.name.split("-")
    index = row.get("underlying", "") or prefix
    expiry = date.fromisoformat(row["expiry"])
    right = row[right_col]
    if index not in ("NIFTY", "SENSEX") or index != prefix or expiry.isoformat() != "-".join((year, month, day)):
        raise ValueError("index or expiry differs from declared archive identity")
    if right not in ("CE", "PE") or any(row.get(key) not in (None, "", right) for key in SCHEMAS):
        raise ValueError("unsupported or conflicting option right")
    start = datetime.strptime(row["datetime_ist"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=IST)
    if start.date() != expiry or start.second % 10:
        raise ValueError("unsupported session or ten-second start clock")
    o, h, low, c, volume, strike = (Decimal(row[key]) for key in ("open", "high", "low", "close", "volume", "strike"))
    if not all(value.is_finite() for value in (o, h, low, c, volume, strike)):
        raise ValueError("nonfinite price or volume")
    if not (0 <= low <= min(o, c) <= max(o, c) <= h and volume >= 0 and strike > 0):
        raise ValueError("invalid OHLC or volume")
    observed, missing, invalid = (int(row[key]) for key in (count_col, "missing_source_seconds", "invalid_volume_source_seconds"))
    if not (0 < observed <= 10 and observed + missing == 10 and 0 <= invalid <= observed):
        raise ValueError("inconsistent source-second counts")
    oi = Decimal(row[oi_col]) if row[oi_col] else None
    if oi is not None and (not oi.is_finite() or oi < 0):
        raise ValueError("invalid open interest")
    return EvidenceBar(index, expiry, strike, right, start, start + STEP, (o, h, low, c), volume,
                       oi, observed, missing, invalid, fingerprint, line)


def insert(bars, rejected, bar):
    key = bar.key, bar.start
    prior = bars.get(key)
    if key in rejected:
        return
    if prior is None:
        bars[key] = bar
    elif prior.values != bar.values:
        rejected.add(key)
        del bars[key]


def clock(stamp):
    return datetime.fromisoformat(stamp).replace(tzinfo=IST)


def window(bars, key, first, last):
    steps = max(0, int((last - first) // STEP))
    chunk = [bars.get((key, first + k * STEP)) for k in range(steps)]
    return dict(expected=steps, present=sum(b is not None for b in chunk),
                complete=sum(b is not None and b.complete for b in chunk),
                complete_positive=sum(b is not None and b.complete and b.volume > 0 for b in chunk))


def audit():
    guard("native")
    document = read(SOURCE)
    orders = document["orders"]
    wanted = {(r["index"], r["date"], r["strike"], r["right"]) for r in orders}
    bars, conflicts, seen, legacy = {}, set(), defaultdict(list), defaultdict(dict)
    bad, files = Counter(), Counter()
    for name, note in document["ten_second_sources"].items():
        path = ROOT / name
        fingerprint = sha(path)
        if fingerprint != note["sha256"]:
            raise ValueError(f"Archive differs from preceding freeze: {path}")
        with path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            columns = schema(reader.fieldnames or [])
            if columns is None:
                files["unknown"] += 1
                continue
            files[columns[0]] += 1
            for line, row in enumerate(reader, 2):
                # Track the exact predecessor's volume-only calculation separately
                # from stricter OHLC and provenance validation.
                key = (row.get("underlying") or path.name.split("-")[0], row["expiry"],
                       float(row["strike"]), row[columns[0]])
                if key not in wanted:
                    continue
                stamp = row["datetime_ist"]
                volume = float(row["volume"])
                if columns[0] == "option":
                    previous = legacy[key].get(stamp)
                    legacy[key][stamp] = volume if previous is None or previous == volume else 0
                try:
                    bar = parse(row, columns, path, fingerprint, line)
                except (ValueError, ArithmeticError) as exc:
                    bad[str(exc)] += 1
                    continue
                seen[bar.key].append(bar.start)
                insert(bars, conflicts, bar)
    result, full = [], set()
    for order in orders:
        key = order["index"], order["date"], order["strike"], order["right"]
        intent = clock(order["intent"])
        start = intent.replace(hour=order["m_arrival_minute"] // 60, minute=order["m_arrival_minute"] % 60)
        slots = sorted({stamp for stamp in seen[key] if start <= stamp < start + timedelta(minutes=1) and stamp >= intent})
        candidates = [bars[key, stamp] for stamp in slots if (key, stamp) in bars and bars[key, stamp].volume > 0]
        strict = [bar for bar in candidates if bar.complete and bar.end <= start + timedelta(minutes=1)]
        full.update((bar.key, bar.start) for bar in strict)
        legacy_count = sum(v > 0 and start <= clock(t) < start + timedelta(minutes=1) and clock(t) >= intent
                           for t, v in legacy[key].items())
        receipt = {k: order[k] for k in ("index", "date", "source", "arm", "action", "contract", "intent", "m_arrival_minute")}
        receipt.update(legacy=legacy_count, matched=[b.start.isoformat(sep=" ") for b in candidates],
                       strict=[dict(start=b.start.isoformat(sep=" "), available=b.end.isoformat(sep=" "),
                                    file_sha256=b.file_hash, line=b.line) for b in strict])
        if strict:
            receipt["previous_minute"] = window(bars, key, start - timedelta(minutes=1), start)
            receipt["through_1514"] = window(bars, key, start, start.replace(hour=15, minute=14, second=0))
        result.append(receipt)
    matched = [r for r in result if r["matched"]]
    expected = read(PROPOSAL / "native-matches44.json")
    comparison_fields = ("index", "date", "source", "arm", "action", "contract", "intent", "m_arrival_minute")
    projected = [{k: r[k] for k in comparison_fields} | {"matched_times": [t[:19] for t in r["matched"]]}
                 for r in matched]
    if projected != expected:
        raise ValueError("Canonical adapter did not reproduce the previous normalized match receipt")
    write(HERE / "native44.json", dict(
        observations=len(orders), legacy=sum(r["legacy"] > 0 for r in result), normalized=len(matched),
        strict=sum(bool(r["strict"]) for r in result), strict_distinct_bars=len(full),
        unique_clocks=len({(r["contract"], r["intent"], r["action"]) for r in matched}),
        dates=sorted({r["date"] for r in matched}), files=dict(files), rejected_rows=dict(bad),
        conflicted_intervals=len(conflicts), rows=result,
        clock_semantics="Declared interval start; OHLC and total volume available at interval end",
        tails="Option coverage through deadline. No actual depth or complete source lifecycle certified."))
    print("legacy, normalized, strict bars:", 0, len(matched), len(full), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze("native", [Path(__file__), SOURCE, PROPOSAL / "native-matches44.json"],
               dict(candidates=["LEGACY", "DECLARED_SCHEMA", "STRICT_INTERVAL"],
                    interval="10s start in IST; available at end", tail="15:14 modeled deadline"))
    else:
        audit()
