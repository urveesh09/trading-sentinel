"""Seal one one-minute snapshot and one engine manifest per kept NIFTY expiry (EN636-EN640, run 1).

Reads the history database read-only through the engine's own `bar_snapshot` helper, for the roster
dates that survive the settlement check (AMENDMENT A1). Writes `_local/sessions/NIFTY-<date>.sqlite`
and `.json` (ignored by Git) and the committed index `sessions636.json` (date -> manifest hash,
database hash, lot, settlement value in paise, tariff).

    python -B build636.py            # builds, refuses to overwrite
"""
from dataclasses import asdict
from pathlib import Path
import json
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common636 as C  # noqa: E402
from docs.research.simulation.expiry_replay.bar_snapshot import snapshot  # noqa: E402
from docs.research.simulation.expiry_replay.bars import BarSession  # noqa: E402
from docs.research.simulation.expiry_replay.evidence import Calendar, File, Settlement, Tariff  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import digest, write_new  # noqa: E402

LOTS = C.SIM / "2026-11-27-expiry-en476" / "economics-coverage43.json"
SESSIONS = C.LOCAL / "sessions"
INDEX = HERE / "sessions636.json"
# Declared fee schedule. Exchange, SEBI and IPFT charges and GST are the engine's NIFTY proxy
# (EN564 roster.py); brokerage is the plan's conservative Rs 20 + 18% GST per order, including on exercise.
EXCHANGE = (.0003553 + .000001 + .000000001) * 1.18
BROKERAGE_PAISE = 2360
STAMP_BUY = .00003


def sale_stt(day):
    """STT on the sale of an option, on the premium: 0.0625% to 2024-09-30, 0.1% to 2026-03-31, 0.15% after."""
    return .000625 if day < "2024-10-01" else .001 if day < "2026-04-01" else .0015


def exercise_stt(day):
    """STT on an exercised option, on the intrinsic value: 0.125% to 2026-03-31, 0.15% from 2026-04-01."""
    return .00125 if day < "2026-04-01" else .0015


def tariff(day, lot):
    return Tariff(BROKERAGE_PAISE, EXCHANGE + STAMP_BUY, EXCHANGE + sale_stt(day), lot,
                  "NIFTY dated STT; engine NIFTY charge proxy; brokerage Rs 20 + GST per order and on exercise",
                  exercise_rate=EXCHANGE + exercise_stt(day), exercise_fixed=BROKERAGE_PAISE)


def kept_dates():
    """The 72 dates whose stored daily close is the official close (amended check, verify636.json)."""
    rows = json.loads((HERE / "verify636.json").read_text(encoding="utf-8"))["per_date"]
    days = [d for d in C.nifty_roster() if rows[d]["amended"] == "PASS"]
    if len(days) != 72:
        raise ValueError(f"Expected 72 kept dates, found {len(days)}")
    return days, rows


def main():
    days, checks = kept_dates()
    lots = json.loads(LOTS.read_text(encoding="utf-8"))["days"]["NIFTY"]
    SESSIONS.mkdir(parents=True, exist_ok=True)
    index = {}
    for day in days:
        lot = lots[day]["lot"]
        path, manifest = SESSIONS / f"NIFTY-{day}.sqlite", SESSIONS / f"NIFTY-{day}.json"
        if manifest.exists():
            raise FileExistsError(manifest)
        sha = snapshot(C.HISTORY, path, [("NIFTY", day)], 60, spot_and_options=True)
        official = round(checks[day]["settlement"] * 100)
        spec = BarSession(day, "NIFTY", lot, 5, "EN476 lot cohort (economics-coverage43.json), NSE circular expiry cohorts",
                          60, 0, None, Calendar.late_expiry(), tariff(day, lot), File(path, sha),
                          settlement=Settlement(official, "stored NIFTY kind=daily close; deep-ITM check verify636.json"))
        payload = asdict(spec)
        payload["database"]["path"] = path.name
        write_new(manifest, dict(format="breeze-sqlite-v1", **payload))
        BarSession.read(manifest)
        index[day] = dict(manifest_sha256=digest(manifest), database_sha256=sha, lot=lot, settlement_paise=official)
    write_new(INDEX, dict(dates=index, source=str(C.HISTORY), calendar="Calendar.late_expiry()",
                          tariff_note="see build636.tariff; sale STT dated 0.0625/0.1/0.15%, exercise STT 0.125/0.15%"))
    print("sealed", len(index), "sessions")


if __name__ == "__main__":
    main()
