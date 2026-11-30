"""Shared read-only paths and loaders for EN643-EN647 (nothing here writes or downloads)."""
from pathlib import Path
import json
import sqlite3

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
REPO = SIM.parent.parent.parent
EN584 = SIM / "2026-11-29-expiry-en584"
PF = SIM / "2026-11-29-expiry-sensex-open"
COVERAGE = SIM / "2026-11-27-expiry-en476" / "economics-coverage43.json"
HIST = Path.home() / "sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite"
GST = 1.18
FIXED_NOW = 2360          # paise: Rs 20 brokerage + 18% GST, the engine's per-order fixed charge


def write_json(path, value):
    Path(path).write_bytes((json.dumps(value, indent=1, sort_keys=True) + "\n").encode("utf-8"))


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def counts(index):
    """EN584's frozen per-date cue clocks for the used (exposed) dates of one index."""
    return read_json(EN584 / "benchmark-counts.json")[index]["sessions"]


def used_days(index):
    """The used dates (NIFTY 76, SENSEX 63): the only dates this study ever opens, sealed ones are never listed."""
    return sorted(d for d, r in counts(index).items() if r["disposition"] == "COVERED")


def coverage(index):
    return read_json(COVERAGE)["days"][index]


def en584_book(index, day, key):
    return read_json(EN584 / "_local/benchmark-books" / f"{index}-{day}.json")["books"].get(key)


def pf_book(index, day, key):
    return read_json(PF / "_local/books" / f"{index}-{day}.json")["books"].get(key)


def history():
    """Read-only handle on the Breeze history database (rows are read by explicit date)."""
    conn = sqlite3.connect(HIST.resolve().as_uri() + "?mode=ro", uri=True, timeout=5)
    conn.execute("PRAGMA query_only=1")
    return conn


def brokerage_paise(rupees):
    """Brokerage in rupees per order before GST -> paise with 18% GST (20 -> 2360)."""
    return round(rupees * GST * 100)


def expected_sale_rate(day):
    """The engine's sale-side rate for a NIFTY expiry session: 0.1% STT to 2026-03-31, 0.15% from 2026-04-01
    (plus the exchange and regulatory part, 0.042%). Used only to check the saved rates, never to re-price."""
    return 0.0019204 if day >= "2026-04-01" else 0.0014204


def check_freeze(freeze):
    """The freeze file must be committed byte for byte, and every file it hashes must be unchanged."""
    from hashlib import sha256
    import sys
    sys.path.insert(0, str(REPO))
    from docs.research.simulation.expiry_replay.workflow import committed
    committed(Path(freeze))
    for name, digest in read_json(freeze)["hashes"].items():
        path = REPO / name if "/" in name else HERE / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed since the freeze: {name}")
