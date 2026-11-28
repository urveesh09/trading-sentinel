"""Seal selected dates from local Breeze SQLite history into a Dev snapshot."""
from argparse import ArgumentParser
from contextlib import closing
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile
from types import SimpleNamespace
import os
import sqlite3

from .bars import INTERVAL, allow_session, read_rows
from .workflow import digest, permitted


def snapshot(source, target, sessions, native, *, allow_prospective=False, spot_and_options=False):
    target = permitted(target)
    if target.exists():
        raise FileExistsError(target.name)
    if native not in INTERVAL or len(sessions) != len(set(sessions)):
        raise ValueError("Expected a native width and unique underlying/date pairs")
    for underlying, day in sessions:
        allow_session(SimpleNamespace(underlying=underlying, date=day, exposure="EXPOSED"),
                      allow_prospective)
    tmp = None
    try:
        with NamedTemporaryFile(dir=target.parent, delete=False) as handle:
            tmp = Path(handle.name)
        with closing(sqlite3.connect(tmp)) as db, db:
            db.execute("""CREATE TABLE candles (
                kind TEXT, underlying TEXT, expiry TEXT, strike REAL, opt TEXT, interval TEXT,
                datetime TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL,
                PRIMARY KEY(kind, underlying, expiry, strike, opt, interval, datetime))""")
            for underlying, day in sessions:
                spec = SimpleNamespace(underlying=underlying, date=day, native_seconds=native)
                # Short read transactions per explicitly requested day. Never write the source.
                with closing(sqlite3.connect(Path(source).resolve().as_uri() + "?mode=ro", uri=True,
                                             timeout=2)) as raw:
                    rows = read_rows(raw, spec, spot_and_options=spot_and_options)
                if not any(x[0] == "option" for x in rows):
                    raise ValueError(f"No same-expiry option bars for {underlying} {day}")
                db.executemany("INSERT INTO candles VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                               ((kind, underlying, expiry, strike, opt, INTERVAL[native], *tail)
                                for kind, expiry, strike, opt, *tail in rows))
        os.link(tmp, target)
    finally:
        if tmp is not None:
            tmp.unlink()
    return digest(target)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--native", required=True, type=int, choices=sorted(INTERVAL))
    parser.add_argument("--session", action="append", nargs=2, metavar=("INDEX", "YYYY-MM-DD"), required=True)
    parser.add_argument("--allow-prospective", action="store_true")
    parser.add_argument("--spot-and-options", action="store_true",
                        help="Use the canonical Breeze index stream and same-expiry options, excluding futures")
    args = parser.parse_args()
    sessions = [(underlying, date.fromisoformat(day).isoformat()) for underlying, day in args.session]
    if any(index not in ("NIFTY", "SENSEX") for index, day in sessions):
        parser.error("Expected NIFTY or SENSEX")
    sha = snapshot(args.source, args.out, sessions, args.native, allow_prospective=args.allow_prospective,
                   spot_and_options=args.spot_and_options)
    print(f"Sealed {len(sessions)} requested sessions; sha256 {sha}")


if __name__ == "__main__":
    main()
