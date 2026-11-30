"""Load a kept date's sealed session and index bars (hash-checked). No other source is read."""
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common636 as C  # noqa: E402
import est636 as E  # noqa: E402
from docs.research.simulation.expiry_replay.bars import BarSession  # noqa: E402

SESSIONS = C.LOCAL / "sessions"


def session(date):
    """The sealed BarSession of one kept date (database hash verified by BarTape / verify_files)."""
    spec = BarSession.read(SESSIONS / f"NIFTY-{date}.json")
    spec.verify_files()
    return spec


def load_day(date):
    spec = session(date)
    rows = {}
    with closing(sqlite3.connect(spec.database.path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        for stamp, high, low, close in db.execute(
                "SELECT datetime, high, low, close FROM candles WHERE kind='index' AND underlying='NIFTY' "
                "AND interval='1minute' AND datetime BETWEEN ? AND ? ORDER BY datetime",
                (date + " 13:59:00", date + " 15:29:59")):
            rows[int(stamp[11:13]) * 60 + int(stamp[14:16])] = (high, low, close)
    return E.Day(date, rows, spec.settlement.price_paise / 100)


def kept():
    import json
    return sorted(json.loads((HERE / "sessions636.json").read_text(encoding="utf-8"))["dates"])
