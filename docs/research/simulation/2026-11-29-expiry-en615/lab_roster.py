"""Count-only roster for the 2019-22 NIFTY direction lab (C2, C4). No price value is returned.

    python -B lab_roster.py <new-roster.json>

Rows are fetched by their full key for one exact census date, kinds 'index' and
'future' only. Bar validity and agreement between overlapping mirrors are tested
inside SQLite; only stamps, flags and counts come back.

The C3 first/last-stamp test is reported two ways, because the stored rows include
pre-open and post-close stamps: over all rows, and over the 09:15-15:29 start
stamps that every minute tape in this project keeps. The roster chooses neither.
"""
from contextlib import closing
from itertools import combinations
import json
import sqlite3
import sys

from common615 import HERE, RESEARCH, SIM
from docs.research.simulation.expiry_replay.protection import protected
from docs.research.simulation.expiry_replay.workflow import digest, write_new

CENSUS = SIM / "2026-11-17-expiry-en" / "census.json"
MIRRORS = ("fno/2026-11-16-sn316/_local/mirror-nifty-2019.sqlite",
           "fno/2026-11-17-sn476/_local/mirror-2020.sqlite",
           "fno/2026-11-17-sn476/_local/mirror-2021E.sqlite",
           "fno/2026-11-16-sn366/_local/mirror-2021L.sqlite",
           "fno/2026-11-16-sn366/_local/mirror-2022.sqlite",
           "fno/2026-11-13-sn186/_local/mirror-2022.sqlite")
FIRST_DAY, LAST_DAY = "2019-01-01", "2022-12-31"
A_YEARS, B_YEARS = ("2019", "2020"), ("2021", "2022")
WINDOW = ("12:00:00", "15:14:00")   # 195 minutes, start stamps
MIN_MINUTES = 190
OPENING, SIGNAL_CLOSE = "09:15:00", "14:29:00"
FIRST_STAMP, LAST_STAMP, STAMP_SHARE = "09:15:00", "15:29:00", .95
READINGS = ("all_rows", "continuous_session")
A_MINIMUM, B_MINIMUM = 70, 85
VALID = ("coalesce(open>0 and high>0 and low>0 and close>0 and low<=min(open,close)"
         " and max(open,close)<=high, 0)")
KEY = ("kind=? and underlying='NIFTY' and expiry=? and strike=0 and opt='' and interval='1minute'"
       " and datetime>=? and datetime<=?")
COLUMNS = ("open", "high", "low", "close", "volume", "oi")


def census_days():
    rows = json.loads(CENSUS.read_text(encoding="utf-8"))
    days = sorted({r["e"] for r in rows if r["u"] == "NIFTY" and FIRST_DAY <= r["e"] <= LAST_DAY})
    if any(protected("NIFTY", d) for d in days):
        raise PermissionError("A protected date is in the census range")
    return days


def check_day(day):
    if not (FIRST_DAY <= day <= LAST_DAY) or protected("NIFTY", day):
        raise PermissionError("Outside the authorised 2019-2022 range: " + day)
    return day + " 00:00:00", day + " 23:59:59"


def connect(name):
    return sqlite3.connect((RESEARCH / name).resolve().as_uri() + "?mode=ro", uri=True)


def future_expiries(conn):
    """Distinct futures contract expiries by key seeks only."""
    out, last = [], ""
    while True:
        value = conn.execute("select min(expiry) from candles where kind='future' and underlying='NIFTY'"
                             " and expiry>?", (last,)).fetchone()[0]
        if value is None:
            return out
        out.append(value)
        last = value


def stamps(conn, kind, expiry, day):
    lo, hi = check_day(day)
    if kind not in ("index", "future"):
        raise PermissionError("Only index and future rows are authorised")
    rows = conn.execute(f"select substr(datetime,12), {VALID} from candles where {KEY} order by datetime",
                        (kind, expiry, lo, hi)).fetchall()
    return {stamp: bool(valid) for stamp, valid in rows}


def agreement(pair, kind, expiry, day):
    """(duplicated rows, rows that differ in any stored value) between two mirrors, counted in SQL."""
    lo, hi = check_day(day)
    differ = " or ".join(f"a.{c} is not b.{c}" for c in COLUMNS)
    join = " and ".join(f"b.{c}=a.{c}" for c in ("kind", "underlying", "expiry", "strike", "opt",
                                                   "interval", "datetime"))
    where = " and ".join(("a.kind=?", "a.underlying='NIFTY'", "a.expiry=?", "a.strike=0", "a.opt=''",
                          "a.interval='1minute'", "a.datetime>=?", "a.datetime<=?"))
    with closing(connect(pair[0])) as conn:
        conn.execute("attach database ? as other", ((RESEARCH / pair[1]).resolve().as_uri() + "?mode=ro",))
        row = conn.execute(f"select count(*), coalesce(sum({differ}),0) from main.candles a"
                           f" join other.candles b on {join} where {where}", (kind, expiry, lo, hi)).fetchone()
    return row[0], row[1]


def inside(stamp_map, lo, hi):
    return sum(valid for stamp, valid in stamp_map.items() if lo <= stamp <= hi)


def edges(found, reading):
    """[first, last] stamp under one reading of 'session stamps'."""
    if reading == "continuous_session":
        found = [s for s in found if FIRST_STAMP <= s <= LAST_STAMP]
    elif reading != "all_rows":
        raise ValueError(reading)
    return [min(found), max(found)] if found else [None, None]


def row_of(day, conns, expiries):
    held = {}   # (kind, expiry) -> {mirror: stamp map}
    for name, conn in conns.items():
        index = stamps(conn, "index", "", day)
        if index:
            held.setdefault(("index", ""), {})[name] = index
        for expiry in expiries[name]:
            if expiry >= day:
                future = stamps(conn, "future", expiry, day)
                if future:
                    held.setdefault(("future", expiry), {})[name] = future
    duplicated = differing = 0
    for (kind, expiry), by_mirror in held.items():
        for pair in combinations(sorted(by_mirror), 2):
            same, bad = agreement(pair, kind, expiry, day)
            duplicated += same
            differing += bad
    def union(key):
        out = {}
        for stamp_map in held.get(key, {}).values():
            for stamp, valid in stamp_map.items():
                out[stamp] = out.get(stamp, False) or valid
        return out
    fronts = sorted(e for k, e in held if k == "future")
    front = fronts[0] if fronts else None
    index, future = union(("index", "")), union(("future", front)) if front else {}
    reasons = []
    if inside(index, *WINDOW) < MIN_MINUTES:
        reasons.append("INDEX_MINUTES")
    if front is None or inside(future, *WINDOW) < MIN_MINUTES:
        reasons.append("FUTURE_MINUTES")
    if differing:
        reasons.append("MIRRORS_DISAGREE")
    return dict(
        day=day, half="A" if day[:4] in A_YEARS else "B", front_expiry=front,
        index_mirrors=sorted(held.get(("index", ""), {})),
        future_mirrors=sorted(held.get(("future", front), {})) if front else [],
        index_minutes=inside(index, *WINDOW), future_minutes=inside(future, *WINDOW),
        invalid_rows=sum(not v for v in index.values()) + sum(not v for v in future.values()),
        stamps={reading: {kind: edges(found, reading) for kind, found in
                          (("index", index), ("future", future))} for reading in READINGS},
        rows_before_session=dict(index=sum(s < FIRST_STAMP for s in index),
                                 future=sum(s < FIRST_STAMP for s in future)),
        rows_after_session=dict(index=sum(s > LAST_STAMP for s in index),
                                future=sum(s > LAST_STAMP for s in future)),
        l5_bars=bool(index.get(OPENING)) and bool(index.get(SIGNAL_CLOSE)),
        duplicated_rows=duplicated, differing_rows=differing, admitted=not reasons, reasons=reasons)


def stamp_shares(rows, reading):
    out = {}
    for year in A_YEARS + B_YEARS:
        chosen = [r for r in rows if r["admitted"] and r["day"][:4] == year]
        cell = dict(dates=len(chosen))
        for kind in ("index", "future"):
            for at, (end, wanted) in enumerate((("first", FIRST_STAMP), ("last", LAST_STAMP))):
                found = sum(r["stamps"][reading][kind][at] == wanted for r in chosen)
                cell[f"{kind}_{end}_share"] = found / len(chosen) if chosen else 0.0
        cell["passes"] = bool(chosen) and all(v >= STAMP_SHARE for k, v in cell.items() if k.endswith("_share"))
        out[year] = cell
    return out


def support(rows, years_ok):
    out = {}
    for half, years, minimum in (("A", A_YEARS, A_MINIMUM), ("B", B_YEARS, B_MINIMUM)):
        chosen = [r for r in rows if r["admitted"] and r["day"][:4] in years and r["day"][:4] in years_ok]
        out[half] = dict(dates=len(chosen), l5_dates=sum(r["l5_bars"] for r in chosen), minimum=minimum,
                         supported=len(chosen) >= minimum)
    return out


def build():
    days = census_days()
    conns = {name: connect(name) for name in MIRRORS}
    try:
        expiries = {name: future_expiries(conn) for name, conn in conns.items()}
        rows = [row_of(day, conns, expiries) for day in days]
    finally:
        for conn in conns.values():
            conn.close()
    tests = {}
    for reading in READINGS:
        shares = stamp_shares(rows, reading)
        years_ok = [y for y, cell in shares.items() if cell["passes"]]
        tests[reading] = dict(by_year=shares, years_passing=years_ok, support=support(rows, years_ok))
    reasons = {}
    for row in rows:
        for reason in row["reasons"]:
            reasons[reason] = reasons.get(reason, 0) + 1
    return dict(
        purpose="EN617-EN621 direction lab. COUNT ONLY: no price value was returned or scored.",
        census=dict(path=CENSUS.relative_to(SIM).as_posix(), sha256=digest(CENSUS), nifty_2019_22=len(days)),
        mirrors={name: dict(sha256=digest(RESEARCH / name), bytes=(RESEARCH / name).stat().st_size)
                 for name in MIRRORS},
        rules=dict(window=list(WINDOW), minimum_minutes=MIN_MINUTES, valid_bar=VALID,
                   front_future="MIN(expiry) >= date with rows that day, over all mirrors",
                   duplicates_compared=list(COLUMNS), stamp_share=STAMP_SHARE),
        excluded_reasons=reasons, duplicated_rows=sum(r["duplicated_rows"] for r in rows),
        differing_rows=sum(r["differing_rows"] for r in rows),
        stamp_test=tests, dates=rows)


if __name__ == "__main__":
    target = HERE / sys.argv[1]
    result = build()
    write_new(target, result)
    for reading, test in result["stamp_test"].items():
        print(reading, "years", test["years_passing"], "support", test["support"])
    print("excluded", result["excluded_reasons"], "duplicated", result["duplicated_rows"],
          "differing", result["differing_rows"])
