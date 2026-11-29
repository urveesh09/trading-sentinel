"""Offline, chronological scoreboard for independently audited future receipts."""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from subprocess import check_output
import sys

import archives as A
from docs.research.simulation.expiry_replay.protection import protected
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

HERE = A.HERE
ROOT = A.SIM.parents[2]
FREEZE = HERE / "forward-freeze.json"
IST = timezone(timedelta(hours=5, minutes=30))
PRIMARY = "P21-10K"
REFS = {
    "P21-LEGACY": (A.PRE45 / "economics-v2-freeze.json", "M dated-cost exact proxy",
                   "native management, original adds, continuous legacy floor and sweep"),
    PRIMARY: (A.PRE46 / "budget-v3-freeze.json", "M dated-cost owner-budget proxy",
              "full_remaining; actual picker and paid adds, continuous FIFO wallet and sweep"),
    "EN527-Q": (A.SIM / "2026-11-28-expiry-en553/entry-freeze.json", "Q received-depth proxy",
                "plain retest, base fees, one lot, C0, .25s/3s; independent session wallet"),
}


def binding():
    files = [Path(__file__), HERE / "archives.py",
             A.SIM / "expiry_replay/protected-sessions.json"]
    files.extend(path for path, _, _ in REFS.values())
    sources = {name: dict(file=path.relative_to(ROOT).as_posix(), sha256=digest(path),
                          fidelity=fidelity, policy=policy) for name, (path, fidelity, policy) in REFS.items()}
    return dict(files={p.relative_to(ROOT).as_posix(): digest(p) for p in files},
                books=sources, absent={"E03.2_OPERATIONAL": "Exact offline identity unavailable"},
                opening="Strictly later IST session than the first commit of this executable freeze",
                primary=PRIMARY, mechanics_expiries=10, economic_funded_expiries=20,
                calendar="Chronological official input roster with each listed book present; missing is unknown",
                lanes=["ordinary", "adverse"])


def start():
    committed(FREEZE)
    if read(FREEZE) != binding():
        raise ValueError("Forward executable identity changed")
    output = check_output(["git", "log", "--diff-filter=A", "--reverse", "--format=%cI",
                           "--", FREEZE.relative_to(ROOT).as_posix()], cwd=ROOT, text=True)
    stamp = datetime.fromisoformat(output.splitlines()[0])
    return stamp.astimezone(IST).date().isoformat()


def receipt(index, day, row, name, source):
    if row is None:
        return None
    path = (HERE / row["file"]).resolve()
    if not path.is_relative_to(HERE / "_local" / "forward"):
        raise ValueError("Forward receipt must be local to this registration")
    if digest(path) != row["sha256"]:
        raise ValueError("Forward receipt changed")
    data = read(path)
    if [data[k] for k in ("index", "date", "book", "source_sha256")] != [
            index, day, name, source["sha256"]]:
        raise ValueError("Wrong forward book, policy identity or session")
    if data["fidelity"] != source["fidelity"] or data["verification"] != "ORDER_AND_CASH_AUDITED":
        raise ValueError("Missing declared fidelity and audit")
    for arm in ("ordinary", "adverse"):
        r = data[arm]
        values = [r["net_paise"], r["closed"], r["open_lots"], r["risk_peak_paise"]]
        if (any(type(n) is not int for n in values) or min(values[1:]) < 0
                or values[3] > 1_000_000 or (not values[1] and not values[2] and values[0] != 0)):
            raise ValueError("Contradictory forward outcome")
    return data


def summarize(rows, after, sources):
    keys = []
    for row in rows:
        index, day = row["index"], row["date"]
        if (index not in ("NIFTY", "SENSEX") or date.fromisoformat(day).isoformat() != day
                or day <= after or protected(index, day)):
            raise PermissionError("Pre-freeze, protected or invalid forward date")
        if not row["calendar_attestation"] or set(row["books"]) != set(sources):
            raise ValueError("Every expected session needs calendar evidence and explicit books")
        keys.append((day, index))
    if keys != sorted(set(keys)):
        raise ValueError("Forward calendar must be chronological and unique")
    panels = [(row, {name: receipt(row["index"], row["date"], value, name, sources[name])
                     for name, value in row["books"].items()}) for row in rows]
    complete = [row["date"] + "/" + row["index"] for row, books in panels if any(
        book is not None and not any(book[arm]["open_lots"] for arm in ("ordinary", "adverse"))
        for book in books.values())]
    funded = [(row["date"], row["index"]) for row, books in panels
              if books[PRIMARY] is not None and books[PRIMARY]["ordinary"]["closed"] > 0
              and not books[PRIMARY]["ordinary"]["open_lots"]]
    horizon = funded[19] if len(funded) >= 20 else None
    missing = Counter()
    totals = Counter()
    for row, books in panels:
        if horizon is None or (row["date"], row["index"]) > horizon:
            continue
        for name, book in books.items():
            for arm in ("ordinary", "adverse"):
                key = "/".join((row["index"], name, arm))
                if book is None or book[arm]["open_lots"]:
                    missing[key] += 1
                else:
                    totals[key] += book[arm]["net_paise"]
    return dict(start_after=after, expected_expiries=len(rows), mechanics_complete=complete[:10],
                primary_funded=len(funded), economic_review_through=horizon,
                known_net_paise=dict(totals), unknown_sessions=dict(missing))


if __name__ == "__main__":
    command = sys.argv[1]
    if command == "freeze":
        write_new(FREEZE, binding())
    elif command == "report":
        after = start()
        write_new(Path(sys.argv[3]), summarize(read(Path(sys.argv[2])), after, binding()["books"]))
    else:
        raise ValueError(command)
