"""Build dated eligibility and seal one copy of permitted native input per date."""
from argparse import ArgumentParser
from dataclasses import asdict
from pathlib import Path
import sqlite3

from docs.research.simulation.expiry_replay.bar_snapshot import snapshot
from docs.research.simulation.expiry_replay.bars import BarSession, BarTape
from docs.research.simulation.expiry_replay.evidence import Calendar, File, RESERVED, Tariff
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

HERE = Path(__file__).resolve().parent
LOCAL = HERE / "_local"
PRESENCE = HERE.parent / "2026-11-28-expiry-en564-plan" / "metadata-presence.json"
LOT_DIR = HERE.parent / "2026-11-27-expiry-en476"
ECONOMICS = LOT_DIR / "economics-coverage43.json"
CIRCULARS = LOT_DIR / "sources43.json"
Q_FOUNDATION = HERE.parent / "2026-11-28-expiry-en554" / "foundation-freeze.json"
CALENDAR = Calendar(first_bar=555, last_bar=914, entry_open=34200)
NSE_STRIKE = "NSE short-term options strike interval file; monthly/weekly NIFTY 50"
NSE_TICK = "NSE NIFTY 50 F&O contract spec, Re 0.05"
BSE_TICK = "BSE SENSEX options specifications, Re 0.05; EN476 dated replay check"


def build():
    sources = (PRESENCE, ECONOMICS, CIRCULARS, Q_FOUNDATION)
    for path in sources:
        committed(path)
    present = read(PRESENCE)
    cohorts = read(ECONOMICS)["days"]
    circulars = read(CIRCULARS)
    for key in ("FAOP61415", "FAOP64672", "FAOP70616", "BSE_LOT_20"):
        circular = circulars[key]
        File(LOT_DIR / "_local" / "circulars" / f"{key}.pdf", circular["sha256"]).verify()
    result = []
    for seen in present["presence"]:
        index, day = seen["index"], seen["date"]
        archived = cohorts.get(index, {}).get(day)
        q = index == "NIFTY" and day == "2026-11-17"
        row = dict(index=index, date=day, rows=seen["rows"],
                   status="RESERVED" if (index, day) in RESERVED else "UNKNOWN_EXPOSURE")
        if row["status"] == "RESERVED" or not (archived or q):
            result.append(row)
            continue
        if q:
            cat = read(Q_FOUNDATION)["catalogue"]
            lot, tick, step = cat["lot"], round(cat["tick"] * 100), cat["increment"]
            basis = "EN554 frozen Nov17 dated Q instrument catalogue"
        else:
            lot, tick = archived["lot"], archived["tick_reference_paise"]
            step = 50 if index == "NIFTY" else None
            ids = {25: ["FAOP61415", "FAOP64672"], 50: ["FAOP61415"],
                   65: ["FAOP70616"], 75: ["FAOP64672", "FAOP70616"], 20: ["BSE_LOT_20"]}
            basis = "EN476 lot cohort: " + ", ".join(ids[lot]) if lot else "UNKNOWN"
        row.update(status="EXPOSED" if lot and tick else "UNKNOWN_UNITS",
                   exposure="EN554 archived Nov17" if q else "EN476 dated money roster",
                   lot=lot, tick=tick, step=step, lot_basis=basis,
                   tick_basis="same-day Q catalogue" if q else NSE_TICK if index == "NIFTY" else BSE_TICK,
                   increment_basis="same-day Q catalogue" if q else NSE_STRIKE if step else "UNKNOWN_INCREMENT")
        result.append(row)
    return dict(source=present["source"], sessions=result,
                bindings={str(p.relative_to(HERE.parent)): digest(p) for p in sources})


def tariff(row):
    # Frozen explicit current-schedule proxy, applied uniformly within an exchange.
    # GST applies to the Rs20 per-order brokerage and declared common components.
    exchange = .0003553 if row["index"] == "NIFTY" else .000325
    common = (exchange + .000001 + .000000001) * 1.18
    return Tariff(2360, common + .00003, common + .0015, row["lot"],
                  row["index"] + "_DECLARED_SCHEDULE_PROXY")


def prepare():
    roster = read(HERE / "roster.json")
    committed(HERE / "roster.json")
    folder = LOCAL / "sessions"
    folder.mkdir(exist_ok=True, parents=True)
    rows = {}
    source = Path(roster["source"])
    # Before the optimized snapshot, verify the canonical index stream keys
    # using only key columns. No outcome column is consulted.
    for index in ("NIFTY", "SENSEX"):
        with sqlite3.connect(source.as_uri()+"?mode=ro", uri=True) as db:
            keys = db.execute("SELECT DISTINCT expiry,strike,opt FROM candles WHERE kind='index'"
                              " AND underlying=? AND interval='1second'", (index,)).fetchall()
        if keys != [("", 0., "")]:
            raise ValueError("Unexpected native index key")
    for row in roster["sessions"]:
        if row["status"] != "EXPOSED":
            continue
        key = row["index"] + "-" + row["date"]
        path = folder / (key + ".sqlite")
        manifest = folder / (key + ".json")
        if not manifest.exists():
            sha = (digest(path) if path.exists() else
                   snapshot(source, path, [(row["index"], row["date"])], 1, spot_and_options=True))
            spec = BarSession(row["date"], row["index"], row["lot"], row["tick"], row["lot_basis"],
                              1, 1, None, CALENDAR, tariff(row), File(path, sha))
            payload = asdict(spec)
            payload["database"]["path"] = path.name
            write_new(manifest, dict(format="breeze-sqlite-v1", **payload))
        rows[key] = digest(manifest)
    write_new(HERE / "session-index.json", rows)
    print("Sealed", len(rows), "exposed sessions")


def eligible():
    roster = read(HERE / "roster.json")
    registration = read(HERE / "session-index.json")
    assert set(registration) == {x["index"]+"-"+x["date"] for x in roster["sessions"] if x["status"] == "EXPOSED"}
    for row in roster["sessions"]:
        if row["status"] != "EXPOSED":
            continue
        key = row["index"]+"-"+row["date"]
        path = LOCAL / "sessions" / (key+".json")
        File(path, registration[key]).verify()
        spec = BarSession.read(path)
        if (spec.date, spec.underlying, spec.lot_units, spec.tick_paise, spec.tariff, spec.calendar) != (
            row["date"], row["index"], row["lot"], row["tick"], tariff(row), CALENDAR
        ):
            raise ValueError("Session manifest disagrees with the dated roster")
        yield key, row, spec


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("register", "snapshot"))
    args = parser.parse_args()
    if args.stage == "register":
        data = build()
        write_new(HERE / "roster.json", data)
        from collections import Counter
        print(Counter((x["index"], x["status"]) for x in data["sessions"]))
    else:
        prepare()
